"""
Blueprint Communication: Chat 2 panel (dengan HTTP polling) dan Notifikasi.
"""
from flask import Blueprint, abort, g, jsonify, redirect, render_template, request, url_for

from justtips.extensions import db
from justtips.models import Conversation, Message, Notification, User, VendorProfile, utcnow
from justtips.utils import format_short_dt, login_required

bp = Blueprint("communication", __name__)


def _user_conversations():
    if g.active_mode == "vendor" and g.user.vendor_profile:
        return (
            Conversation.query.filter_by(vendor_id=g.user.vendor_profile.id)
            .order_by(Conversation.updated_at.desc())
            .all()
        )
    return (
        Conversation.query.filter_by(buyer_id=g.user.id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )


def _can_access_conversation(conv: Conversation) -> bool:
    if g.active_mode == "vendor" and g.user.vendor_profile:
        return conv.vendor_id == g.user.vendor_profile.id
    return conv.buyer_id == g.user.id


@bp.route("/chat")
@login_required
def chat():
    q = (request.args.get("q") or "").strip().lower()
    conv_id = request.args.get("c", type=int)

    conversations = _user_conversations()
    if q:
        filtered = []
        for c in conversations:
            partner_name = c.buyer.full_name if g.active_mode == "vendor" else c.vendor.store_name
            if q in partner_name.lower():
                filtered.append(c)
        conversations = filtered

    active_conv = None
    if conv_id:
        candidate = db.session.get(Conversation, conv_id)
        if candidate and _can_access_conversation(candidate):
            active_conv = candidate
    if not active_conv and conversations:
        active_conv = conversations[0]

    # Tandai pesan dari lawan bicara sebagai terbaca
    if active_conv:
        unread = Message.query.filter(
            Message.conversation_id == active_conv.id,
            Message.sender_id != g.user.id,
            Message.is_read.is_(False),
        ).all()
        if unread:
            for m in unread:
                m.is_read = True
            db.session.commit()

    # Hitung unread per percakapan
    unread_map = {}
    for c in conversations:
        unread_map[c.id] = Message.query.filter(
            Message.conversation_id == c.id,
            Message.sender_id != g.user.id,
            Message.is_read.is_(False),
        ).count()

    return render_template(
        "communication/chat.html",
        conversations=conversations,
        active_conv=active_conv,
        unread_map=unread_map,
        q=q,
    )


@bp.route("/chat/mulai/<int:vendor_id>")
@login_required
def start_chat_with_vendor(vendor_id: int):
    vendor = db.session.get(VendorProfile, vendor_id)
    if not vendor:
        abort(404)
    if vendor.user_id == g.user.id:
        return redirect(url_for("communication.chat"))

    conv = Conversation.query.filter_by(buyer_id=g.user.id, vendor_id=vendor.id).first()
    if not conv:
        conv = Conversation(buyer_id=g.user.id, vendor_id=vendor.id)
        db.session.add(conv)
        db.session.commit()
    return redirect(url_for("communication.chat", c=conv.id))


@bp.route("/chat/pembeli/<int:buyer_id>")
@login_required
def start_chat_with_buyer(buyer_id: int):
    if not g.user.vendor_profile:
        abort(403)
    buyer = db.session.get(User, buyer_id)
    if not buyer:
        abort(404)
    conv = Conversation.query.filter_by(
        buyer_id=buyer.id, vendor_id=g.user.vendor_profile.id
    ).first()
    if not conv:
        conv = Conversation(buyer_id=buyer.id, vendor_id=g.user.vendor_profile.id)
        db.session.add(conv)
        db.session.commit()
    return redirect(url_for("communication.chat", c=conv.id))


@bp.route("/chat/<int:conv_id>/kirim", methods=["POST"])
@login_required
def send_message(conv_id: int):
    conv = db.session.get(Conversation, conv_id)
    if not conv or not _can_access_conversation(conv):
        abort(403)

    if request.is_json:
        body = (request.get_json(silent=True) or {}).get("body", "").strip()
    else:
        body = (request.form.get("body") or "").strip()

    if not body:
        if request.is_json:
            return jsonify({"ok": False, "error": "Pesan kosong."}), 400
        return redirect(url_for("communication.chat", c=conv.id))

    msg = Message(conversation_id=conv.id, sender_id=g.user.id, body=body, is_read=False)
    conv.updated_at = utcnow()
    db.session.add(msg)
    db.session.commit()

    if request.is_json:
        return jsonify(
            {
                "ok": True,
                "message": {
                    "id": msg.id,
                    "body": msg.body,
                    "is_me": True,
                    "sender_name": "Anda",
                    "time": format_short_dt(msg.created_at),
                },
            }
        )
    return redirect(url_for("communication.chat", c=conv.id))


@bp.route("/chat/<int:conv_id>/pesan")
@login_required
def poll_messages(conv_id: int):
    """Endpoint HTTP polling berkala untuk mengambil pesan terbaru pada percakapan."""
    conv = db.session.get(Conversation, conv_id)
    if not conv or not _can_access_conversation(conv):
        abort(403)

    after_id = request.args.get("after", 0, type=int)
    msgs = (
        Message.query.filter(Message.conversation_id == conv.id, Message.id > after_id)
        .order_by(Message.created_at.asc())
        .all()
    )
    changed = False
    payload = []
    for m in msgs:
        is_me = m.sender_id == g.user.id
        if not is_me and not m.is_read:
            m.is_read = True
            changed = True
        sender_label = (
            "Anda"
            if is_me
            else (
                conv.vendor.store_name
                if m.sender_id == conv.vendor.user_id
                else conv.buyer.full_name
            )
        )
        payload.append(
            {
                "id": m.id,
                "body": m.body,
                "is_me": is_me,
                "sender_name": sender_label,
                "time": format_short_dt(m.created_at),
            }
        )
    if changed:
        db.session.commit()
    return jsonify({"messages": payload})


@bp.route("/notifikasi")
@login_required
def notifications():
    tab = request.args.get("tab", "all")
    query = Notification.query.filter_by(user_id=g.user.id).order_by(
        Notification.created_at.desc()
    )
    all_notifs = query.all()
    unread_count = sum(1 for n in all_notifs if not n.is_read)
    if tab == "unread":
        items = [n for n in all_notifs if not n.is_read]
    else:
        items = all_notifs
    return render_template(
        "communication/notifications.html",
        items=items,
        tab=tab,
        unread_count=unread_count,
    )


@bp.route("/notifikasi/baca-semua", methods=["POST"])
@login_required
def mark_all_read():
    Notification.query.filter_by(user_id=g.user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    return redirect(url_for("communication.notifications"))


@bp.route("/notifikasi/<int:notif_id>/buka")
@login_required
def open_notification(notif_id: int):
    notif = db.session.get(Notification, notif_id)
    if not notif or notif.user_id != g.user.id:
        abort(404)
    notif.is_read = True
    db.session.commit()
    if notif.action_url and notif.action_url.startswith("/"):
        return redirect(notif.action_url)
    return redirect(url_for("communication.notifications"))
