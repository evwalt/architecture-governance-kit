using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Security.Claims;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;
using LicensingWorkflow.Api.Contracts;
using LicensingWorkflow.Api.Domain;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.TestHost;
using Microsoft.Data.Sqlite;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.IdentityModel.JsonWebTokens;
using Microsoft.IdentityModel.Tokens;

namespace LwaCaseProbe;

/// <summary>
/// Each test pins down one behavior of the unmodified API that the value stream assessment calls an
/// inefficiency or control gap. A passing test means the behavior is present. When the API changes to
/// close a gap, the matching test fails and the assessment should be updated.
/// </summary>
public class CaseProbeTests : IDisposable
{
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web)
    {
        Converters = { new JsonStringEnumConverter() },
    };

    private readonly ProbeFactory _factory = new();
    private readonly HttpClient _alice;
    private readonly HttpClient _rita;
    private readonly HttpClient _sam;

    public CaseProbeTests()
    {
        _alice = _factory.ClientFor("alice-sub", "Alice Applicant", "applicant");
        _rita = _factory.ClientFor("rita-sub", "Rita Reviewer", "reviewer");
        _sam = _factory.ClientFor("sam-sub", "Sam Reviewer", "reviewer");
    }

    public void Dispose() => _factory.Dispose();

    private async Task<ApplicationDetail> Create(string licenseType = "Contractor License")
    {
        var r = await _alice.PostAsJsonAsync("/api/applications", new { licenseType });
        Assert.Equal(HttpStatusCode.Created, r.StatusCode);
        return (await r.Content.ReadFromJsonAsync<ApplicationDetail>(Json))!;
    }

    private static Task<HttpResponseMessage> Move(HttpClient c, int id, ApplicationStatus to, string? note = null) =>
        c.PostAsJsonAsync($"/api/applications/{id}/transitions", new TransitionRequest(to, note), Json);

    private async Task<ApplicationDetail> Submitted()
    {
        var app = await Create();
        Assert.Equal(HttpStatusCode.OK, (await Move(_alice, app.Id, ApplicationStatus.Submitted)).StatusCode);
        return app;
    }

    // Finding 1: no case assignment. Taking a case records ReviewerId, but any reviewer can decide it.
    [Fact]
    public async Task A_reviewer_can_decide_a_case_another_reviewer_took()
    {
        var app = await Submitted();
        await Move(_rita, app.Id, ApplicationStatus.UnderReview);

        var r = await Move(_sam, app.Id, ApplicationStatus.Approved, "Approved by a second reviewer");
        var detail = (await r.Content.ReadFromJsonAsync<ApplicationDetail>(Json))!;

        Assert.Equal(HttpStatusCode.OK, r.StatusCode);
        Assert.Equal("rita-sub", detail.History[1].ChangedBy);
        Assert.Equal("sam-sub", detail.History[2].ChangedBy);
    }

    // Finding 2: the reviewer work list is newest first, so the oldest submitted case is the last one seen.
    [Fact]
    public async Task Reviewer_work_list_puts_the_oldest_submitted_case_last()
    {
        var ids = new List<int>();
        for (var i = 0; i < 25; i++)
            ids.Add((await Submitted()).Id);

        var page1 = await _rita.GetFromJsonAsync<PagedResult<ApplicationSummary>>(
            "/api/applications?status=Submitted", Json);

        Assert.Equal(25, page1!.Total);
        Assert.Equal(20, page1.Items.Count);
        Assert.Equal(ids[^1], page1.Items[0].Id);
        Assert.DoesNotContain(page1.Items, a => a.Id == ids[0]);
    }

    // Finding 3: no rework loop. A reviewer cannot send a case back for more information; the only exits
    // from UnderReview are Approved and Denied, both terminal.
    [Theory]
    [InlineData(ApplicationStatus.Submitted)]
    [InlineData(ApplicationStatus.Draft)]
    public async Task A_reviewer_cannot_return_a_case_to_the_applicant(ApplicationStatus back)
    {
        var app = await Submitted();
        await Move(_rita, app.Id, ApplicationStatus.UnderReview);

        Assert.Equal(HttpStatusCode.Conflict, (await Move(_rita, app.Id, back)).StatusCode);
    }

    [Fact]
    public async Task A_denied_case_is_closed_and_a_retry_is_an_unlinked_new_case()
    {
        var app = await Submitted();
        await Move(_rita, app.Id, ApplicationStatus.UnderReview);
        await Move(_rita, app.Id, ApplicationStatus.Denied, "Missing proof of insurance");

        Assert.Equal(HttpStatusCode.Conflict, (await Move(_alice, app.Id, ApplicationStatus.Submitted)).StatusCode);
        Assert.Equal(HttpStatusCode.Conflict, (await Move(_alice, app.Id, ApplicationStatus.Draft)).StatusCode);

        var retry = await Create();
        Assert.NotEqual(app.Id, retry.Id);
        Assert.Empty(retry.History); // nothing ties the new case to the denied one
    }

    // Finding 4: a denial needs no recorded reason.
    [Fact]
    public async Task A_denial_without_a_reason_is_accepted()
    {
        var app = await Submitted();
        await Move(_rita, app.Id, ApplicationStatus.UnderReview);

        var r = await Move(_rita, app.Id, ApplicationStatus.Denied);
        var detail = (await r.Content.ReadFromJsonAsync<ApplicationDetail>(Json))!;

        Assert.Equal(HttpStatusCode.OK, r.StatusCode);
        Assert.Null(detail.History[^1].Note);
    }

    // Finding 5: the only cycle-time measure is submit to decision. It cannot separate queue wait from review
    // work, and open cases are not in it at all. The clock is modeled: day 0 submit, day 5 review starts, day 6 decision.
    [Fact]
    public async Task Workload_report_hides_queue_wait_and_open_case_age()
    {
        var day0 = new DateTimeOffset(2026, 1, 5, 9, 0, 0, TimeSpan.Zero);
        _factory.Clock.Now = day0;
        var decided = await Submitted();
        await Submitted(); // stays open
        _factory.Clock.Now = day0.AddDays(5);
        await Move(_rita, decided.Id, ApplicationStatus.UnderReview);
        _factory.Clock.Now = day0.AddDays(6);
        await Move(_rita, decided.Id, ApplicationStatus.Approved, "ok");
        _factory.Clock.Now = day0.AddDays(30);

        var report = await _rita.GetFromJsonAsync<WorkloadReport>("/api/reports/workload", Json);
        var detail = await _rita.GetFromJsonAsync<ApplicationDetail>($"/api/applications/{decided.Id}", Json);
        var waited = detail!.History[1].ChangedAt - detail.History[0].ChangedAt;

        Assert.Equal(1, report!.DecidedCount);        // the case open for 30 days is not counted
        Assert.Equal(6.0, report.AverageDaysToDecision); // one number for the whole cycle
        Assert.Equal(5.0, waited.TotalDays);            // 5 of the 6 days were queue wait, visible only in History
    }

    // Finding 6: an applicant cannot withdraw once review starts.
    [Fact]
    public async Task An_applicant_cannot_withdraw_after_review_starts()
    {
        var app = await Submitted();
        await Move(_rita, app.Id, ApplicationStatus.UnderReview);

        Assert.Equal(HttpStatusCode.Conflict, (await Move(_alice, app.Id, ApplicationStatus.Withdrawn)).StatusCode);
    }
}

public class MutableClock : TimeProvider
{
    public DateTimeOffset Now { get; set; } = DateTimeOffset.UtcNow;
    public override DateTimeOffset GetUtcNow() => Now;
}

/// <summary>
/// Same setup as the API's own test factory (tests/LicensingWorkflow.Api.Tests/ApiFactory.cs): private
/// in-memory SQLite, tokens signed with a test key and validated by the real JwtBearer pipeline. Adds a
/// settable clock.
/// </summary>
public class ProbeFactory : WebApplicationFactory<Program>
{
    private const string Issuer = "https://probe-issuer.local/";
    private const string Audience = "licensing-workflow-api";
    private static readonly SymmetricSecurityKey Key =
        new(Encoding.UTF8.GetBytes("probe-only-signing-key-that-is-at-least-256-bits-long"));

    private readonly string _cs = $"Data Source=file:probe-{Guid.NewGuid():N}?mode=memory&cache=shared";
    private readonly SqliteConnection _keepAlive;

    public MutableClock Clock { get; } = new();

    public ProbeFactory()
    {
        _keepAlive = new SqliteConnection(_cs);
        _keepAlive.Open();
    }

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseSetting("ConnectionStrings:Default", _cs);
        builder.UseSetting("Database:Provider", "Sqlite");
        builder.ConfigureTestServices(services =>
        {
            services.AddSingleton<TimeProvider>(Clock);
            services.PostConfigure<JwtBearerOptions>(JwtBearerDefaults.AuthenticationScheme, o =>
            {
                o.Authority = null;
                o.Audience = null;
                o.TokenValidationParameters.ValidIssuer = Issuer;
                o.TokenValidationParameters.ValidAudience = Audience;
                o.TokenValidationParameters.IssuerSigningKey = Key;
            });
        });
    }

    public HttpClient ClientFor(string sub, string name, string role)
    {
        var token = new JsonWebTokenHandler().CreateToken(new SecurityTokenDescriptor
        {
            Issuer = Issuer,
            Audience = Audience,
            Subject = new ClaimsIdentity([new Claim("sub", sub), new Claim("name", name), new Claim("roles", role)]),
            Expires = DateTime.UtcNow.AddMinutes(30),
            SigningCredentials = new SigningCredentials(Key, SecurityAlgorithms.HmacSha256),
        });
        var client = CreateClient();
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", token);
        return client;
    }

    protected override void Dispose(bool disposing)
    {
        base.Dispose(disposing);
        if (disposing)
            _keepAlive.Dispose();
    }
}
