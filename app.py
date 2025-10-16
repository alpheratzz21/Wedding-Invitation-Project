from flask import Flask, request, render_template
from markupsafe import escape
from prometheus_client import Counter, make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware

app = Flask(__name__)

#Prometheus counter = count visits to invite page (label 'guest'optional)
INVITE_COUNT = Counter("invite_requests_total", "Total / Invite requests", ["guest"])

@app.route("/invite")
def invite():
    """
    /invite?to=Rifqi
    - reads query parameter 'to'
    - sanitizes it
    - increments invite metric (by guest label)
    - renders invite.html (Bootstrap CSS via CDN)
    """
    # 1. read query param 'to' 

    guest = request.args.get("to", "").strip()

    # 2. basic sanitization:if empty -> use "GUest"

    if not guest:
        guest_display = "Guest"
    else:
        #escape to avoid HTML injection ; keep original to label metric (safe)
        guest_display = escape(guest)

    # 3. increment prometheus counter (use a safe label value)
    ## labels() requires a value; use 'unknown' if empty
    label = guest if guest else "unknown"

    #keep guest label short to avoid high-cardinality issues in real monitoring
    if len(label) > 50:
        label = label[:50]
    INVITE_COUNT.labels(guest=label).inc()

    # 4. render template with guest_display
    return render_template("invite.html", guest=guest_display)

#expose prometheus WSGI app at /metrics (mount)
#This uses dispatcher so Flask serves both app and Prometheus metrics
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {
    "/metrics": make_wsgi_app()
})

if __name__ == "__main__":
    # debug=True only for local dev; remove when production
    app.run(host="0.0.0.0", port=5000, debug=True)
