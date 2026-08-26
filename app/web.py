from html import escape


def page(title: str, body: str) -> str:
    return f"""<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'>
<title>{escape(title)}</title><style>
:root{{--ink:#19222c;--muted:#657383;--paper:#f5f7f8;--card:#fff;--green:#16705a;--amber:#9a6700;--red:#b42318}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 system-ui,sans-serif}}
main{{max-width:1050px;margin:48px auto;padding:0 20px}} header{{display:flex;justify-content:space-between;align-items:center}}
.card{{background:var(--card);border:1px solid #dde3e7;border-radius:14px;padding:22px;margin:18px 0;box-shadow:0 3px 14px #1b2c3a0b}}
.button,button{{display:inline-block;border:0;border-radius:8px;padding:10px 15px;background:var(--green);color:white;text-decoration:none;cursor:pointer}}
button.danger{{background:var(--red)}} table{{width:100%;border-collapse:collapse}} th,td{{text-align:left;padding:12px 8px;border-bottom:1px solid #e7ebee;vertical-align:top}}
.muted{{color:var(--muted)}} .safe{{color:var(--green)}} .review{{color:var(--amber)}} .protected{{color:var(--red)}}
.bar{{height:14px;background:#e4e9ec;border-radius:8px;overflow:hidden}} .bar span{{display:block;height:100%;background:var(--green)}}
form{{display:inline}} @media(max-width:700px){{table,thead,tbody,tr,th,td{{display:block}} thead{{display:none}} td{{padding:6px 0}} tr{{padding:14px 0;border-bottom:1px solid #ddd}}}}
</style></head><body><main><header><h1>Gmail Storage Guardian</h1></header>{body}</main></body></html>"""


def home(configured: bool, error: str = "") -> str:
    notice = f"<div class='card protected'>{escape(error)}</div>" if error else ""
    if not configured:
        action = "<p class='protected'>Google OAuth is not configured yet. Copy <code>.env.example</code> to <code>.env</code> and add credentials.</p>"
    else:
        action = "<a class='button' href='/auth/login'>Connect Google account</a>"
    return page("Storage Guardian", f"{notice}<div class='card'><h2>Keep space available, safely</h2><p>Find large, low-value messages and review every action before anything moves to Trash.</p>{action}</div>")


def dashboard(quota: dict, candidates: list[dict], notice: str = "") -> str:
    percent = quota.get("percent_used") or 0
    rendered_rows = []
    for candidate in candidates:
        action = ""
        if candidate["decision"] != "protected":
            action = (
                f'<form method="post" action="/messages/{candidate["id"]}/trash">'
                '<button class="danger" onclick="return confirm(\'Move this message to Trash?\')">'
                "Move to Trash</button></form>"
            )
        rendered_rows.append(
            f"""<tr><td><strong>{escape(candidate['subject'])}</strong><br><span class='muted'>{escape(candidate['sender'])}</span></td>
<td>{escape(candidate['received'])}</td><td>{candidate['size_mb']:.2f} MB</td><td class='{candidate['decision']}'>{candidate['decision'].title()}<br><span class='muted'>{escape('; '.join(candidate['reasons']))}</span></td>
<td>{action}</td></tr>"""
        )
    rows = "".join(rendered_rows)
    message = f"<div class='card safe'>{escape(notice)}</div>" if notice else ""
    return page("Dashboard", f"""{message}<div class='card'><h2>{escape(quota.get('email','Google account'))}</h2>
<p><strong>{quota['usage_gb']} GB</strong> of {quota['limit_gb']} GB used ({percent}%)</p><div class='bar'><span style='width:{min(percent,100)}%'></span></div></div>
<div class='card'><h2>Cleanup candidates</h2><p class='muted'>Deterministic rules only. Protected messages cannot be actioned.</p>
<form method='post' action='/scan'><button>Refresh scan</button></form>
<table><thead><tr><th>Message</th><th>Date</th><th>Size</th><th>Safety</th><th>Action</th></tr></thead><tbody>{rows or '<tr><td colspan=5>No candidates found.</td></tr>'}</tbody></table></div>""")
