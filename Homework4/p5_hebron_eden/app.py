"""
Problem 5: Web Comment Board Application (Flask + Jinja2).

Run from this directory:
    python app.py
then open http://127.0.0.1:5000/ in a browser.

Pages:
    /         -- comment page: form for a new comment, table of all comments,
                 and the search form. Asks for the user's name first; the
                 name is kept in the session object.
    /search   -- search results: comments matching the author and the search
                 items (words and #hashtags), plus the search form again.
    /logout   -- forget the user's name.
    /comment  -- POST endpoint used by static/app.js to post a comment
                 without reloading the page (returns JSON).

UI features: clickable hashtags, highlighted search matches, relative
timestamps, flash messages, pagination, a 280-character limit with a live
counter, colored initial avatars, a popular-hashtags sidebar, dark mode and
posting without a page reload. The comment page still works without
JavaScript.

Comments are saved in comments.csv (next to this file) with the columns
author, datetime, hashtags, text.
"""
import csv
import math
import os
import re
import zlib
from collections import Counter
from datetime import datetime

from flask import (Flask, flash, get_template_attribute, jsonify, redirect,
                   render_template, request, session, url_for)
from markupsafe import Markup, escape

app = Flask(__name__)
app.secret_key = "cop4045-p5-comment-board"

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "comments.csv")
FIELDS = ["author", "datetime", "hashtags", "text"]
HASHTAG_RE = re.compile(r"#\w+")
TIME_FMT = "%Y-%m-%d %H:%M:%S"
MAX_LEN = 280      # longest comment allowed, in characters
PER_PAGE = 20      # comments per table page
TOP_TAGS = 15      # hashtags listed in the sidebar


# ------------------------------------------------------------ storage (CSV)
def load_comments():
    """Return all saved comments as a list of dicts, newest first."""
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, newline="", encoding="utf-8") as f:
        comments = list(csv.DictReader(f))
    for c in comments:
        c["tags"] = c["hashtags"].split() if c["hashtags"] else []
    comments.reverse()
    return comments


def save_comment(author, text, hashtags):
    """Append one comment to the CSV file, writing the header if needed."""
    new_file = not os.path.exists(DB_FILE)
    with open(DB_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow({
            "author": author,
            "datetime": datetime.now().strftime(TIME_FMT),
            "hashtags": " ".join(hashtags),
            "text": text,
        })


def parse_hashtags(tag_field, text):
    """Collect unique #hashtags (in order) from the hashtags field and the
    comment text.

    The hashtags field accepts "#NBA,#Heat", "#NBA #Heat" or "NBA, Heat";
    in the comment text only words starting with '#' count.
    """
    found = HASHTAG_RE.findall(tag_field)
    if not found:  # hashtags field typed without '#'
        found = ["#" + w for w in re.findall(r"\w+", tag_field)]
    found += HASHTAG_RE.findall(text)
    tags = []
    for tag in found:
        if tag.lower() not in (x.lower() for x in tags):
            tags.append(tag)
    return tags


# ------------------------------------------------------------------ search
def search_comments(comments, author, query):
    """Return the comments matching author and every item in query.

    author -- substring of the author name (case-insensitive); empty = any.
    query  -- words and #hashtags separated by spaces or commas. A #hashtag
              must be one of the comment's hashtags; a word must appear in
              the comment text or hashtags. All items must match.
    """
    author = author.strip().lower()
    items = search_items(query)
    results = []
    for c in comments:
        if author and author not in c["author"].lower():
            continue
        tags = [t.lower() for t in c["tags"]]
        text = c["text"].lower()
        ok = True
        for item in items:
            if item.startswith("#"):
                ok = item in tags
            else:
                ok = item in text or ("#" + item) in tags
            if not ok:
                break
        if ok:
            results.append(c)
    return results


def search_items(query):
    """Split a search string into lower-case items (words and #hashtags)."""
    return [i for i in re.split(r"[\s,]+", query.strip().lower()) if i]


def paginate(rows):
    """Return (rows on this page, page number, page count) using ?page=."""
    pages = max(1, math.ceil(len(rows) / PER_PAGE))
    page = min(max(request.args.get("page", 1, type=int), 1), pages)
    start = (page - 1) * PER_PAGE
    return rows[start:start + PER_PAGE], page, pages


def popular_tags(comments):
    """Return [(hashtag, count), ...] for the most used hashtags."""
    counts = Counter()
    shown = {}  # lower-case tag -> spelling first seen
    for c in comments:
        for t in c["tags"]:
            counts[t.lower()] += 1
            shown.setdefault(t.lower(), t)
    return [(shown[t], n) for t, n in counts.most_common(TOP_TAGS)]


def validate_comment(text):
    """Return an error message for an invalid comment, or None."""
    if not text:
        return "The comment cannot be empty."
    if len(text) > MAX_LEN:
        return f"Comments are limited to {MAX_LEN} characters."
    return None


# ---------------------------------------------------------- Jinja2 filters
@app.template_filter("ago")
def ago(stamp):
    """'2026-12-07 15:16:12' -> 'just now', '5 min ago', 'Dec 7, 3:16 PM'."""
    when = datetime.strptime(stamp, TIME_FMT)
    secs = (datetime.now() - when).total_seconds()
    if secs < 60:
        return "just now"
    if secs < 3600:
        return f"{int(secs // 60)} min ago"
    if secs < 86400:
        hours = int(secs // 3600)
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    if when.year != datetime.now().year:
        return longtime(stamp)
    return f"{when:%b} {when.day}, {when.hour % 12 or 12}:{when:%M %p}"


@app.template_filter("longtime")
def longtime(stamp):
    """'2026-12-07 15:16:12' -> 'Dec 7, 2026, 3:16 PM' (tooltip text)."""
    when = datetime.strptime(stamp, TIME_FMT)
    return f"{when:%b} {when.day}, {when.year}, {when.hour % 12 or 12}:{when:%M %p}"


@app.template_filter("isotime")
def isotime(stamp):
    """'2026-12-07 15:16:12' -> '2026-12-07T15:16:12' for <time datetime>."""
    return stamp.replace(" ", "T")


@app.template_filter("highlight")
def highlight(text, items):
    """Escape text and wrap each search item found in it in <mark>."""
    if not items:
        return escape(text)
    pattern = re.compile("|".join(re.escape(i) for i in
                                  sorted(items, key=len, reverse=True)),
                         re.IGNORECASE)
    out, last = [], 0
    for m in pattern.finditer(text):
        out.append(escape(text[last:m.start()]))
        out.append(Markup("<mark>%s</mark>") % m.group())
        last = m.end()
    out.append(escape(text[last:]))
    return Markup("").join(out)


@app.template_filter("avatar_color")
def avatar_color(name):
    """A stable color for a user's avatar, picked from a hash of the name."""
    return f"hsl({zlib.crc32(name.lower().encode()) % 360}, 55%, 45%)"


@app.context_processor
def common_vars():
    """Variables every template needs (sidebar, limits, user)."""
    return {"username": session.get("username"),
            "top_tags": popular_tags(load_comments()),
            "max_len": MAX_LEN}


# ------------------------------------------------------------------ routes
@app.route("/", methods=["GET", "POST"])
def comments_page():
    """Comment page: log in by name, post comments, list all comments."""
    if request.method == "POST":
        if "username" in request.form:  # the name form
            name = request.form["username"].strip()
            if name:
                session["username"] = name
                flash(f"Welcome, {name}!", "success")
            else:
                flash("Please enter your name.", "error")
        elif "username" in session:  # the comment form
            text = request.form.get("comment", "").strip()
            error = validate_comment(text)
            if error:
                flash(error, "error")
            else:
                save_comment(session["username"], text,
                             parse_hashtags(request.form.get("hashtags", ""),
                                            text))
                flash("Comment posted.", "success")
        return redirect(url_for("comments_page"))  # avoid re-posting on reload
    rows, page, pages = paginate(load_comments())
    return render_template("comments.html", rows=rows, page=page,
                           pages=pages, items=[])


@app.route("/comment", methods=["POST"])
def post_comment():
    """Post a comment from JavaScript; return JSON with the new table row."""
    if "username" not in session:
        return jsonify(ok=False, error="Please enter your name first."), 401
    text = request.form.get("comment", "").strip()
    error = validate_comment(text)
    if error:
        return jsonify(ok=False, error=error), 400
    save_comment(session["username"], text,
                 parse_hashtags(request.form.get("hashtags", ""), text))
    comment_row = get_template_attribute("_macros.html", "comment_row")
    return jsonify(ok=True, message="Comment posted.",
                   row=str(comment_row(load_comments()[0], [])))


@app.route("/search")
def search_page():
    """Search results page for the author and search items."""
    author = request.args.get("author", "")
    query = request.args.get("query", "")
    results = search_comments(load_comments(), author, query)
    rows, page, pages = paginate(results)
    return render_template("search.html", author=author, query=query,
                           total=len(results), rows=rows, page=page,
                           pages=pages, items=search_items(query))


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("comments_page"))


if __name__ == "__main__":
    app.run(debug=True)
