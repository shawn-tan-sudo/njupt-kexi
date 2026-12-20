import os
import secrets
from flask import (Flask, abort, flash, g, redirect, render_template,
                   request, session, url_for)
import pymysql

app = Flask(__name__)
app.secret_key = os.getenv('KEXI_KEY') or secrets.token_hex(32)
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
LABELS = {2: '空位充足', 1: '少量空位', 0: '已坐满', None: '待确认'}


def query(sql, params=()):
    if 'db' not in g:
        g.db = pymysql.connect(
            host='127.0.0.1', port=int(os.getenv('DB_PORT', '3306')),
            unix_socket=os.getenv('DB_SOCKET'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            database='njupt_kexi', charset='utf8mb4', autocommit=True,
            cursorclass=pymysql.cursors.DictCursor)
    with g.db.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall() if cur.description else cur.rowcount


@app.teardown_appcontext
def close_db(error):
    if 'db' in g:
        g.pop("db").close()


@app.before_request
def identify():
    allowed = ('start', 'end', 'gap', 'power', 'free', 'zone')
    g.filters = {k: request.args[k] for k in allowed if k in request.args}
    if 'owner' not in session:
        session['owner'] = secrets.token_hex(16)
        session.permanent = True
    if request.method == 'POST':
        if request.form.get('token') != session['owner']:
            abort(403)


# 只关联半小时内最新的一条反馈，时间相同时用主键决定顺序。
LOOKUP = """
SELECT r.*, x.mins+r.extra AS go, y.mins+r.extra AS onward,
       p.seats, p.note,
       TIMESTAMPDIFF(MINUTE, p.seen, NOW(6)) AS age,
       EXISTS(SELECT 1 FROM report m
              WHERE m.room_id=r.id AND m.owner=%s) AS mine
FROM spot r
JOIN building s ON s.id=%s
JOIN building t ON t.id=%s
JOIN walk x ON x.a=LEAST(s.id,r.building_id)
           AND x.b=GREATEST(s.id,r.building_id)
JOIN walk y ON y.a=LEAST(t.id,r.building_id)
           AND y.b=GREATEST(t.id,r.building_id)
LEFT JOIN report p ON p.id=(
    SELECT id FROM report WHERE room_id=r.id
    AND seen > NOW(6) - INTERVAL 30 MINUTE AND seen <= NOW(6)
    ORDER BY seen DESC, id DESC LIMIT 1)
"""


@app.get('/')
def home():
    places = {b['id']: b['name'] for b in query(
        'SELECT id, name FROM building ORDER BY id')}
    args = request.args
    counts = dict.fromkeys(['全部', '教学楼', '学科楼', '图书馆'], 0)
    zone = args.get('zone', '全部')
    try:
        start = int(args.get('start', 1))
        end = int(args.get('end', 4))
        gap = int(args.get('gap', 45))
    except ValueError:
        abort(400)
    if start not in places or end not in places or zone not in counts:
        abort(400)
    if not 10 <= gap <= 240:
        abort(400)
    rows = query(LOOKUP, (session['owner'], start, end))
    rooms = []
    for r in rows:
        r['left'] = gap - r['go'] - r['onward'] - 5
        if r['left'] <= 0 or ('power' in args and not r['power']):
            continue
        if 'free' in args and not r['seats']:
            continue
        counts['全部'] += 1
        counts[r['zone']] += 1
        if zone in ('全部', r['zone']):
            rooms.append(r)
    # 先看空位把握，再比较自习时间。
    order = {2: 0, 1: 1, None: 2, 0: 3}
    rooms.sort(key=lambda r: (order[r['seats']], -r['left'], r['id']))
    return render_template('home.html', rooms=rooms, labels=LABELS,
                           places=places, start=start, end=end, gap=gap,
                           counts=counts, zone=zone)


@app.route('/room/<int:rid>', methods=['GET', 'POST'])
def edit(rid):
    rooms = query('SELECT * FROM spot WHERE id=%s', (rid,))
    if not rooms:
        abort(404)
    key = (rid, session['owner'])
    back = url_for('home', **g.filters)
    if request.method == 'GET':
        own = query('SELECT * FROM report WHERE room_id=%s AND owner=%s',
                    key)
        return render_template('edit.html', room=rooms[0], back=back,
                               own=own[0] if own else {}, labels=LABELS)

    form = request.form
    if form.get('action') == 'delete':
        n = query('DELETE FROM report WHERE room_id=%s AND owner=%s', key)
        flash('已撤回你的反馈' if n else '你还没有提交过反馈')
    else:
        seats = form.get('seats', type=int)
        note = form.get('note', '').strip()
        if seats not in (0, 1, 2) or len(note) > 40:
            abort(400)
        query("""INSERT INTO report (room_id, owner, seats, note)
                 VALUES (%s, %s, %s, %s)
                 ON DUPLICATE KEY UPDATE seats=%s, note=%s, seen=NOW(6)
              """, key + (seats, note, seats, note))
        flash(rooms[0]['name'] + '的座况已更新，感谢分享！')
    return redirect(back, code=303)


if __name__ == '__main__':
    app.run(port=5233)
