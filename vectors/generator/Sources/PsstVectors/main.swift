// PSST (R-2612): cross-platform L2 test vectors, emitted by the iOS codecs themselves (psst-ios r/26.12).
// Every "content" below is the exact output of the Swift codec (keys sorted); every "accept" case is the codec's
// actual parse result for the given input. Run: swift run PsstVectors <out.json> -AppleLanguages '(sk)'
import Foundation
import PsstContacts
import PsstContent
import PsstHistory
import PsstOrganize
import PsstRooms
import PsstTools

func obj(_ json: String) -> Any {
    (try? JSONSerialization.jsonObject(with: Data(json.utf8), options: [.fragmentsAllowed])) ?? json
}

func roundTrip(_ object: [String: Any]) -> Any { // normalise through JSON (e.g. Int32 → number)
    obj(String(data: try! JSONSerialization.data(withJSONObject: object, options: [.sortedKeys]), encoding: .utf8)!)
}

func vector(_ id: String, kind: String, type: String, stateKey: String? = nil, content: Any, note: String? = nil) -> [String: Any] {
    var v: [String: Any] = ["id": id, "kind": kind, "type": type, "content": content]
    if let stateKey { v["state_key"] = stateKey }
    if let note { v["note"] = note }
    return v
}

func accept(_ id: String, input: Any, result: Any, note: String? = nil) -> [String: Any] {
    var v: [String: Any] = ["id": id, "input": input, "ios_result": result]
    if let note { v["note"] = note }
    return v
}

let null = NSNull()
let ts: UInt64 = 1_764_400_000_000 // 2025-11-29T07:06:40Z
let me = "@alice:psst.pro"
let bob = "@bob:psst.pro"
let channelRoom = "!channel:psst.pro"
let discussionRoom = "!discussion:psst.pro"
let groupRoom = "!group:psst.pro"
let post = "$post1"
let anchor = "$anchor1"
let root = "$topicroot1"

var features: [[String: Any]] = []

// MARK: 1 channels

do {
    let state = PsstChannelState(discussionRoomID: discussionRoom, via: ["psst.pro"])
    let discussion = PsstChannelDiscussionState(channelRoomID: channelRoom, via: ["psst.pro"])
    let request = PsstChannelCreationRequest(name: "Novinky Bratislava", topic: "Správy z mesta", access: .publicLink,
                                             aliasLocalPart: "novinky-bratislava", creatorUserID: me)
    func spec(_ s: PsstRoomCreationSpec) -> [String: Any] {
        var pl: [String: Any] = ["events": s.powerLevels.events.mapValues { Int($0) }]
        if let v = s.powerLevels.usersDefault { pl["users_default"] = Int(v) }
        if let v = s.powerLevels.eventsDefault { pl["events_default"] = Int(v) }
        if let v = s.powerLevels.stateDefault { pl["state_default"] = Int(v) }
        if let v = s.powerLevels.ban { pl["ban"] = Int(v) }
        if let v = s.powerLevels.kick { pl["kick"] = Int(v) }
        if let v = s.powerLevels.redact { pl["redact"] = Int(v) }
        if let v = s.powerLevels.invite { pl["invite"] = Int(v) }
        let joinRule: Any = switch s.joinRule {
        case .publicJoin: "public"
        case .invite: "invite"
        case .restricted(let roomID): ["join_rule": "restricted", "allow": [["type": "m.room_membership", "room_id": roomID]]]
        }
        return ["name": s.name, "topic": s.topic ?? null, "encrypted": s.isEncrypted,
                "preset": s.preset == .publicChat ? "public_chat" : "private_chat",
                "join_rule": joinRule, "history_visibility": s.historyVisibility,
                "room_alias_name": s.aliasLocalPart ?? null, "power_level_content_override": pl]
    }
    let postObject = PsstChannelPost(eventID: post, senderName: "Alice", body: "Dnes o 18:00 otvárame novú knižnicu na Obchodnej ulici.", timestamp: Date(timeIntervalSince1970: 1_764_400_000))
    features.append([
        "feature": 1, "name": "channels (+ linked encrypted discussion room, comments)",
        "vectors": [
            vector("channel_state", kind: "state", type: PsstRoomsEventType.channel, stateKey: "", content: obj(state.json),
                   note: "in the channel room"),
            vector("channel_discussion_state", kind: "state", type: PsstRoomsEventType.channelDiscussion, stateKey: "", content: obj(discussion.json),
                   note: "in the discussion room"),
            vector("channel_room_create", kind: "create_room", type: "createRoom", content: roundTrip(spec(PsstChannelSpecs.channelRoom(request))),
                   note: "SDK-independent spec (PsstRoomCreationSpec); always encrypted (m.room.encryption in initial_state); creator gets 100"),
            vector("discussion_room_create", kind: "create_room", type: "createRoom",
                   content: roundTrip(spec(PsstChannelSpecs.discussionRoom(request, channelRoomID: channelRoom))),
                   note: "name/topic are localized (sk here)"),
            vector("anchor_message", kind: "message", type: "m.room.message",
                   content: roundTrip(PsstChannelEvents.anchorContent(post: postObject, channelRoomID: channelRoom, channelName: "Novinky Bratislava", via: ["psst.pro"])),
                   note: "sent into the DISCUSSION room by the first commenter/reactor; body localized; earliest anchor wins (then smaller event ID)"),
            vector("comment", kind: "message", type: "m.room.message",
                   content: roundTrip(PsstChannelEvents.commentContent(body: "Super, prídem!", anchorEventID: anchor, latestThreadEventID: "$comment0")),
                   note: "standard thread reply to the anchor"),
            vector("comment_first", kind: "message", type: "m.room.message",
                   content: roundTrip(PsstChannelEvents.commentContent(body: "Prvý komentár", anchorEventID: anchor, latestThreadEventID: nil))),
            vector("reaction", kind: "message", type: "m.reaction",
                   content: roundTrip(PsstChannelEvents.reactionContent(key: "👍", anchorEventID: anchor))),
            vector("invite_link_alias", kind: "link", type: "text",
                   content: PsstChannelSpecs.inviteLink(roomID: channelRoom, canonicalAlias: "#novinky-bratislava:psst.pro", serverName: "psst.pro") ?? null),
            vector("invite_link_id", kind: "link", type: "text",
                   content: PsstChannelSpecs.inviteLink(roomID: channelRoom, canonicalAlias: nil, serverName: "psst.pro") ?? null),
        ],
        "accept": [
            accept("channel_state_ok", input: obj(#"{"version":1,"discussion_room":"!d:psst.pro","via":["psst.pro"],"extra":1}"#),
                   result: PsstChannelState(json: #"{"version":1,"discussion_room":"!d:psst.pro","via":["psst.pro"],"extra":1}"#).map { obj($0.json) } ?? null),
            accept("channel_state_empty_removed", input: obj("{}"), result: PsstChannelState(json: "{}").map { obj($0.json) } ?? null,
                   note: "empty content = not a channel"),
            accept("channel_state_bad_discussion_id", input: obj(#"{"version":1,"discussion_room":"d"}"#),
                   result: PsstChannelState(json: #"{"version":1,"discussion_room":"d"}"#).map { obj($0.json) } ?? null),
            accept("discussion_state_missing_channel", input: obj(#"{"version":1}"#),
                   result: PsstChannelDiscussionState(json: #"{"version":1}"#).map { obj($0.json) } ?? null),
            accept("anchor_ref_ok", input: obj(#"{"msgtype":"m.text","body":"…","eu.macet.psst.channel_post":{"room_id":"!c:psst.pro","event_id":"$p"}}"#),
                   result: PsstChannelPostRef(messageContent: obj(#"{"msgtype":"m.text","body":"…","eu.macet.psst.channel_post":{"room_id":"!c:psst.pro","event_id":"$p"}}"#) as! [String: Any]).map { $0.content } ?? null),
            accept("anchor_ref_malformed", input: obj(#"{"msgtype":"m.text","body":"x","eu.macet.psst.channel_post":{"room_id":"c","event_id":"p"}}"#),
                   result: PsstChannelPostRef(messageContent: obj(#"{"msgtype":"m.text","body":"x","eu.macet.psst.channel_post":{"room_id":"c","event_id":"p"}}"#) as! [String: Any]).map { $0.content } ?? null,
                   note: "null = plain message, render body"),
        ],
    ])
}

// MARK: 2 topics

do {
    let state = PsstTopicsState(enabled: true, closed: ["$closedroot"])
    func parsed(_ original: String, _ edit: String?) -> Any {
        PsstTopicCodec.parse(originalEventJSON: original, latestEditEventJSON: edit).map { ["title": $0.title, "closed": $0.closed] as [String: Any] } ?? null
    }
    let rootJSON = PsstJSON.string(["type": "m.room.message", "content": PsstTopicCodec.rootContent(title: "Výlet")])
    let editJSON = PsstJSON.string(["type": "m.room.message", "content": PsstTopicCodec.editContent(rootEventID: root, title: "Výlet v sobotu", closed: true)])
    features.append([
        "feature": 2, "name": "topics as tabs (threads)",
        "vectors": [
            vector("topics_state", kind: "state", type: PsstRoomsEventType.topics, stateKey: "", content: obj(state.json),
                   note: "group room; only admins (state_default) change it; closed = root event IDs closed by an admin"),
            vector("topics_state_off", kind: "state", type: PsstRoomsEventType.topics, stateKey: "", content: obj(PsstTopicsState(enabled: false).json)),
            vector("topic_root", kind: "message", type: "m.room.message", content: obj(PsstJSON.string(PsstTopicCodec.rootContent(title: "Výlet")))),
            vector("topic_edit_rename_close", kind: "message", type: "m.room.message",
                   content: obj(PsstJSON.string(PsstTopicCodec.editContent(rootEventID: root, title: "Výlet v sobotu", closed: true))),
                   note: "author renames/closes with m.replace; reopen = closed:false + 📌"),
            vector("topic_reply", kind: "message", type: "m.room.message",
                   content: ["msgtype": "m.text", "body": "Idem aj ja", "m.relates_to": ["rel_type": "m.thread", "event_id": root, "is_falling_back": true, "m.in_reply_to": ["event_id": root]]],
                   note: "NOT codec output: replies are ordinary Element X thread replies sent by the SDK"),
        ],
        "accept": [
            accept("topics_state_garbage", input: obj(#"{"enabled":"yes","closed":["x",5,"$a"]}"#),
                   result: obj(PsstTopicsState(json: #"{"enabled":"yes","closed":["x",5,"$a"]}"#).json)),
            accept("topic_parse_root", input: obj(rootJSON), result: parsed(rootJSON, nil)),
            accept("topic_parse_with_edit", input: ["original": obj(rootJSON), "latest_edit": obj(editJSON)], result: parsed(rootJSON, editJSON)),
            accept("topic_parse_not_topic", input: obj(#"{"content":{"msgtype":"m.text","body":"hi"}}"#),
                   result: parsed(#"{"content":{"msgtype":"m.text","body":"hi"}}"#, nil)),
            accept("topic_parse_blank_title", input: obj(#"{"content":{"msgtype":"m.text","body":"📌 ","eu.macet.psst.topic":{"title":"  "}}}"#),
                   result: parsed(#"{"content":{"msgtype":"m.text","body":"📌 ","eu.macet.psst.topic":{"title":"  "}}}"#, nil)),
        ],
    ])
}

// MARK: 3 round video + voice trim

do {
    let marker = PsstRoundVideo.extraContentJSON
    let formatter = DateFormatter()
    formatter.locale = Locale(identifier: "en_US_POSIX"); formatter.timeZone = TimeZone(identifier: "UTC"); formatter.dateFormat = "yyyyMMdd-HHmmss"
    let filename = "psst-round-video-\(formatter.string(from: Date(timeIntervalSince1970: TimeInterval(ts / 1000)))).mp4"
    let example: [String: Any] = [
        "msgtype": "m.video", "body": filename, "filename": filename,
        "file": ["url": "mxc://psst.pro/VIDEO", "key": ["kty": "oct", "alg": "A256CTR", "ext": true, "key_ops": ["encrypt", "decrypt"], "k": "…"], "iv": "…", "hashes": ["sha256": "…"], "v": "v2"],
        "info": ["mimetype": PsstRoundVideo.mimeType, "w": PsstRoundVideo.side, "h": PsstRoundVideo.side, "duration": 7400, "size": 912_345,
                 "thumbnail_file": ["url": "mxc://psst.pro/THUMB", "…": "encrypted like file"],
                 "thumbnail_info": ["mimetype": PsstRoundVideo.thumbnailMimeType, "w": PsstRoundVideo.side, "h": PsstRoundVideo.side, "size": 12_000],
                 "circle": true],
        PsstRoundVideo.markerKey: true,
    ]
    func isRound(_ json: String) -> Bool { PsstRoundVideo.isRoundVideo(eventJSON: json) }
    features.append([
        "feature": 3, "name": "round video messages + voice message trimming",
        "vectors": [
            vector("round_video_extra_content", kind: "message_extra", type: "m.room.message", content: obj(marker),
                   note: "exact codec output: merged into the SDK-built m.video content (UploadParameters.extraContentJson)"),
            vector("round_video_example", kind: "message", type: "m.room.message", content: example,
                   note: "ILLUSTRATIVE (built by the Rust SDK sendVideo with VideoInfo.circle=true): square 384x384 H.264+AAC mono MP4 ≤ 60 s, encrypted file + encrypted JPEG thumbnail; the SDK's serialisation of VideoInfo.circle may be `circle` or `org.matrix.msc4546.circle` inside info — receivers must accept both and the top-level psst marker; body = file name psst-round-video-yyyyMMdd-HHmmss.mp4 (iOS also treats that file-name prefix as a fallback marker)"),
            vector("voice_trim", kind: "message", type: "m.room.message",
                   content: ["msgtype": "m.audio", "body": "Voice message.ogg", "org.matrix.msc3245.voice": [:] as [String: Any], "org.matrix.msc1767.audio": ["duration": 4200, "waveform": [0, 512, 1024]], "info": ["mimetype": "audio/ogg", "duration": 4200], "file": ["url": "mxc://…", "…": "encrypted"]],
                   note: "ILLUSTRATIVE: trimming happens before sending; the event is the unchanged Element X voice message (duration/waveform of the trimmed copy). Nothing new on the wire."),
        ],
        "accept": [
            accept("round_marker", input: obj(#"{"content":{"msgtype":"m.video","body":"a.mp4","eu.macet.psst.round_video":true}}"#), result: isRound(#"{"content":{"msgtype":"m.video","body":"a.mp4","eu.macet.psst.round_video":true}}"#)),
            accept("round_msc4546_stable", input: obj(#"{"msgtype":"m.video","body":"a.mp4","info":{"circle":true}}"#), result: isRound(#"{"msgtype":"m.video","body":"a.mp4","info":{"circle":true}}"#)),
            accept("round_msc4546_unstable", input: obj(#"{"msgtype":"m.video","body":"a.mp4","info":{"org.matrix.msc4546.circle":true}}"#), result: isRound(#"{"msgtype":"m.video","body":"a.mp4","info":{"org.matrix.msc4546.circle":true}}"#)),
            accept("round_marker_not_bool", input: obj(#"{"msgtype":"m.video","body":"a.mp4","eu.macet.psst.round_video":"yes"}"#), result: isRound(#"{"msgtype":"m.video","body":"a.mp4","eu.macet.psst.round_video":"yes"}"#),
                   note: "false = render as a normal (square) video"),
        ],
    ])
}

// MARK: 4 checklists

do {
    let checklist = PsstChecklist(id: "a1b2c3d4e5f6", title: "Nákup", items: [.init(id: "i1", text: "Mlieko"), .init(id: "i2", text: "Chlieb <celozrnný>")], allowOthersToAdd: true)
    func decoded(_ json: String) -> Any {
        PsstChecklist.decode(eventJSON: json).map { obj(String(decoding: try! JSONEncoder.sorted.encode($0), as: UTF8.self)) } ?? null
    }
    features.append([
        "feature": 4, "name": "checklists",
        "vectors": [
            vector("checklist_message", kind: "message", type: "m.room.message", content: roundTrip(checklist.contentJSONObject),
                   note: "ids are random 12 hex chars when created (PsstChecklist.newID)"),
            vector("tick_reaction", kind: "message", type: "m.reaction",
                   content: ["m.relates_to": ["rel_type": "m.annotation", "event_id": "$checklist", "key": PsstChecklist.tickKey("Mlieko")]],
                   note: "tick = reaction key '✅ ' + item text; untick = redact own reaction; item done if anyone ticked"),
            vector("add_reaction", kind: "message", type: "m.reaction",
                   content: ["m.relates_to": ["rel_type": "m.annotation", "event_id": "$checklist", "key": PsstChecklist.addKey("Maslo")]],
                   note: "add item = reaction '➕ ' + text; counted from the author always, from others only when allow_others_to_add"),
        ],
        "accept": [
            accept("checklist_roundtrip", input: roundTrip(checklist.contentJSONObject), result: decoded(PsstJSON.string(checklist.contentJSONObject))),
            accept("checklist_dupes_and_blank", input: obj(#"{"msgtype":"m.text","body":"☐ a","eu.macet.psst.checklist":{"id":"x","items":[{"id":"1","text":" A "},{"id":"2","text":"a"},{"id":"3","text":""}]}}"#),
                   result: decoded(#"{"msgtype":"m.text","body":"☐ a","eu.macet.psst.checklist":{"id":"x","items":[{"id":"1","text":" A "},{"id":"2","text":"a"},{"id":"3","text":""}]}}"#),
                   note: "items trimmed, case-insensitive dupes and empty dropped; missing title = \"\", missing allow_others_to_add = false"),
            accept("checklist_no_items", input: obj(#"{"msgtype":"m.text","body":"x","eu.macet.psst.checklist":{"id":"x","items":[]}}"#),
                   result: decoded(#"{"msgtype":"m.text","body":"x","eu.macet.psst.checklist":{"id":"x","items":[]}}"#), note: "null = render body"),
            accept("checklist_missing_id", input: obj(#"{"msgtype":"m.text","body":"x","eu.macet.psst.checklist":{"items":[{"id":"1","text":"a"}]}}"#),
                   result: decoded(#"{"msgtype":"m.text","body":"x","eu.macet.psst.checklist":{"items":[{"id":"1","text":"a"}]}}"#)),
        ],
    ])
}

extension JSONEncoder {
    static var sorted: JSONEncoder {
        let e = JSONEncoder(); e.outputFormatting = [.sortedKeys, .withoutEscapingSlashes]; return e
    }
}

// MARK: 5 scheduled / repeating

do {
    let session = PsstServerSession(homeserverURL: URL(string: "https://chat.psst.pro")!, accessToken: "TOKEN")
    let send = DelayedEventsAPI.sendRequest(session: session, roomID: "!plain:psst.pro", transactionID: "psst-sched-TXN",
                                            content: DelayedEventsAPI.textContent(body: "Pripomienka: porada o 10:00"), delayMilliseconds: 3_600_000)!
    let cancel = DelayedEventsAPI.updateRequest(session: session, delayID: "syd_abc", action: .cancel)!
    func http(_ r: URLRequest) -> [String: Any] {
        ["method": r.httpMethod ?? "GET", "url": r.url!.absoluteString, "authorization": r.value(forHTTPHeaderField: "Authorization") ?? null,
         "body": r.httpBody.map { obj(String(decoding: $0, as: UTF8.self)) } ?? null]
    }
    var cal = Calendar(identifier: .gregorian); cal.timeZone = TimeZone(identifier: "Europe/Bratislava")!
    let iso = ISO8601DateFormatter(); iso.timeZone = TimeZone(identifier: "Europe/Bratislava")!; iso.formatOptions = [.withInternetDateTime]
    let monthlyAnchor = iso.date(from: "2026-01-31T09:00:00+01:00")!
    let dailyAnchor = iso.date(from: "2026-03-28T09:00:00+01:00")!
    func occ(_ anchor: Date, _ rule: ScheduleRepeat) -> [String] {
        (0..<4).compactMap { ScheduleMath.occurrence($0, anchor: anchor, repeat: rule, calendar: cal) }.map { iso.string(from: $0) }
    }
    let list = try? DelayedEventsAPI.parseList(Data(#"{"delayed_events":[{"delay_id":"d1","room_id":"!r:psst.pro","type":"m.room.message","delay":60000,"running_since":1764400000000},{"room_id":"!x"}],"next_batch":"n2"}"#.utf8))
    var listEvents: [[String: Any]] = []
    for e in list?.events ?? [] {
        var d: [String: Any] = ["delay_id": e.delayID]
        d["room_id"] = e.roomID; d["type"] = e.type; d["delay"] = e.delay; d["running_since"] = e.runningSince
        listEvents.append(d)
    }
    let listResult: [String: Any] = ["events": listEvents, "next_batch": (list?.nextBatch).map { $0 as Any } ?? null]
    let v5: [[String: Any]] = [

            vector("delayed_send_unencrypted_room", kind: "http", type: "MSC4140", content: http(send),
                   note: "ONLY unencrypted rooms (server sees content anyway). Response {\"delay_id\":\"…\"}. Repeating: keep the next 10 occurrences on the server, top up. Max delay 365 d."),
            vector("delayed_cancel", kind: "http", type: "MSC4140", content: http(cancel)),
            vector("delayed_list", kind: "http", type: "MSC4140", content: http(DelayedEventsAPI.listRequest(session: session)!)),
            vector("device_mode_encrypted_room", kind: "message", type: "m.room.message", content: DelayedEventsAPI.textContent(body: "Pripomienka"),
                   note: "encrypted rooms: text stays on the device (protected file), sent through the normal E2EE path when due — a plain m.text, nothing psst-specific on the wire"),
            vector("monthly_occurrences_from_jan31", kind: "math", type: "ScheduleMath", content: occ(monthlyAnchor, .monthly),
                   note: "always computed from the anchor: 31st clamps to the month's last day, then back to 31"),
            vector("daily_occurrences_over_dst", kind: "math", type: "ScheduleMath", content: occ(dailyAnchor, .daily),
                   note: "daily keeps local wall-clock time across DST (Europe/Bratislava, 2026-03-29)"),
    ]
    features.append([
        "feature": 5, "name": "scheduled and repeating messages",
        "vectors": v5,
        "accept": [
            accept("versions_supports", input: obj(#"{"unstable_features":{"org.matrix.msc4140":true}}"#),
                   result: DelayedEventsAPI.supportsDelayedEvents(versionsJSON: Data(#"{"unstable_features":{"org.matrix.msc4140":true}}"#.utf8))),
            accept("list_parse", input: obj(#"{"delayed_events":[{"delay_id":"d1","room_id":"!r:psst.pro","type":"m.room.message","delay":60000,"running_since":1764400000000},{"room_id":"!x"}],"next_batch":"n2"}"#),
                   result: listResult,
                   note: "entries without delay_id are skipped; the later MSC shape uses `scheduled` instead of `delayed_events`"),
        ],
    ])
}

// MARK: 6 saved messages

do {
    let record = PsstSavedMessagesRecord(roomID: "!saved:psst.pro", createdTimestamp: ts)
    let source = PsstSavedMessageSource(roomID: groupRoom, roomName: "Rodina", eventID: "$orig", senderID: bob, senderName: "Bob",
                                        date: Date(timeIntervalSince1970: TimeInterval(ts / 1000)))
    let sk = Locale(identifier: "sk_SK"), utc = TimeZone(identifier: "UTC")!
    features.append([
        "feature": 6, "name": "Saved messages",
        "vectors": [
            vector("saved_pointer", kind: "account_data", type: PsstOrganizeEventType.savedMessages, content: obj(record.encoded()),
                   note: "room = personal encrypted room (only me); created on demand; race: oldest created_ts wins, then smaller room ID (0 = oldest)"),
            vector("saved_quote", kind: "message", type: "m.room.message",
                   content: obj(PsstSavedMessageContent.json(PsstSavedMessageContent.quote(text: "Kúp chlieb\na mlieko", source: source, locale: sk, timeZone: utc))),
                   note: "sent into the Saved room (encrypted); attribution line localized + device locale/time zone (here sk_SK, UTC)"),
            vector("saved_media_attribution", kind: "message", type: "m.room.message",
                   content: obj(PsstSavedMessageContent.json(PsstSavedMessageContent.mediaAttribution(source: source, locale: sk, timeZone: utc))),
                   note: "media are re-sent like a forward (same encrypted file) and followed by this notice"),
        ],
        "accept": [
            accept("saved_pointer_no_ts", input: obj(#"{"room_id":"!s:psst.pro"}"#),
                   result: PsstSavedMessagesRecord.decode(#"{"room_id":"!s:psst.pro"}"#).map { obj($0.encoded()) } ?? null),
            accept("saved_pointer_bad_id", input: obj(#"{"room_id":"s","created_ts":1}"#),
                   result: PsstSavedMessagesRecord.decode(#"{"room_id":"s","created_ts":1}"#).map { obj($0.encoded()) } ?? null),
            accept("saved_winner", input: [obj(#"{"version":1,"room_id":"!b:psst.pro","created_ts":5}"#), obj(#"{"version":1,"room_id":"!a:psst.pro","created_ts":5}"#)],
                   result: obj(PsstSavedMessagesRecord.winner(PsstSavedMessagesRecord(roomID: "!b:psst.pro", createdTimestamp: 5), PsstSavedMessagesRecord(roomID: "!a:psst.pro", createdTimestamp: 5)).encoded())),
        ],
    ])
}

// MARK: 7 folders

do {
    let set = PsstFolderSet(folders: [
        PsstFolder(id: "6F0A", name: "Práca", emoji: "💼", includedRoomIDs: ["!a:psst.pro"], includeGroups: true, excludedRoomIDs: ["!b:psst.pro"], excludeMuted: true),
        PsstFolder(id: "7B1C", name: "Neprečítané", includeDirect: true, includeGroups: true, includeChannels: true, excludeRead: true),
    ])
    func decoded(_ json: String) -> Any {
        do { let s = try PsstFolderSet.decode(json); return ["encoded": obj(s.encoded()), "read_only": s.isReadOnly] as [String: Any] } catch { return "error: \(error)" }
    }
    let messy = #"{"version":1,"folders":[{"id":"x","name":"A","include":{"room_ids":["!r:psst.pro","!r:psst.pro","bad"],"direct":1},"unknown":true},{"id":"x","name":"dupe"},{"name":"no id"}]}"#
    features.append([
        "feature": 7, "name": "folders",
        "vectors": [
            vector("folders", kind: "account_data", type: PsstOrganizeEventType.folders, content: obj(set.encoded()),
                   note: "global account data (NOT E2EE): names, rule flags, room IDs only; array order = tab order; last write wins; max 20; newer version = read-only"),
        ],
        "accept": [
            accept("folders_messy", input: obj(messy), result: decoded(messy), note: "dupe/invalid ids dropped, unknown keys ignored, numbers as bools"),
            accept("folders_newer_version", input: obj(#"{"version":2,"folders":[]}"#), result: decoded(#"{"version":2,"folders":[]}"#), note: "shown, never overwritten"),
            accept("folders_missing", input: obj(#"{"version":1}"#), result: decoded(#"{"version":1}"#)),
        ],
    ])
}

// MARK: 8 no forwarding

do {
    features.append([
        "feature": 8, "name": "no forwarding / no saving",
        "vectors": [
            vector("no_forward_on", kind: "state", type: PsstOrganizeEventType.noForward, stateKey: "", content: obj(PsstNoForwardContent.json(enabled: true)),
                   note: "admins (state_default 50); psst apps hide forward, copy, translate, save/share media, copy code, Save to Saved; texts must say it only works in psst apps and doesn't stop screenshots"),
            vector("no_forward_off", kind: "state", type: PsstOrganizeEventType.noForward, stateKey: "", content: obj(PsstNoForwardContent.json(enabled: false))),
        ],
        "accept": [
            accept("nf_number", input: obj(#"{"enabled":1}"#), result: PsstNoForwardContent.isEnabled(json: #"{"enabled":1}"#)),
            accept("nf_empty", input: obj("{}"), result: PsstNoForwardContent.isEnabled(json: "{}")),
            accept("nf_string", input: obj(#"{"enabled":"true"}"#), result: PsstNoForwardContent.isEnabled(json: #"{"enabled":"true"}"#)),
        ],
    ])
}

// MARK: 9 GIFs

do {
    let search = CommonsGifAPI.searchRequest(query: " mačka ", accessToken: "TOKEN")!
    let commons = #"{"query":{"pages":{"12":{"pageid":12,"index":2,"title":"File:Dancing cat.gif","imageinfo":[{"url":"https://upload.wikimedia.org/wikipedia/commons/a/ab/Dancing_cat.gif","thumburl":"https://app.psst.pro/gif/media/wikipedia/commons/thumb/a/ab/Dancing_cat.gif/200px-Dancing_cat.gif","width":320,"height":240,"size":123456,"mime":"image/gif","extmetadata":{"Artist":{"value":"<a href=\"x\">Jane</a>"},"LicenseShortName":{"value":"CC BY-SA 4.0"}}}]},"13":{"pageid":13,"index":1,"title":"File:Evil.gif","imageinfo":[{"url":"https://evil.example/x.gif","mime":"image/gif"}]},"14":{"pageid":14,"index":3,"title":"File:Pic.png","imageinfo":[{"url":"https://upload.wikimedia.org/p.png","mime":"image/png"}]}}}}"#
    let items = (try? CommonsGifAPI.parseSearch(Data(commons.utf8))) ?? []
    features.append([
        "feature": 9, "name": "GIFs through the psst proxy",
        "vectors": [
            vector("gif_search_request", kind: "http", type: "gif-proxy",
                   content: ["method": search.httpMethod ?? "GET", "url": search.url!.absoluteString, "authorization": search.value(forHTTPHeaderField: "Authorization") ?? ""],
                   note: "query trimmed; iOS sends no offset (first page only); Bearer = Matrix access token"),
            vector("gif_message", kind: "message", type: "m.room.message",
                   content: ["msgtype": "m.image", "body": items.first?.fileName ?? "", "info": ["mimetype": "image/gif", "w": 320, "h": 240, "size": 123_456], "file": ["url": "mxc://…", "…": "encrypted (EncryptedFile)"]],
                   note: "ILLUSTRATIVE (built by the SDK media upload): GIF bytes fetched through the proxy, uploaded encrypted, body = file name"),
        ],
        "accept": [
            accept("commons_parse", input: obj(commons),
                   result: items.map { ["id": $0.id, "title": $0.title, "file_name": $0.fileName, "media_url": $0.mediaURL.absoluteString, "thumbnail_url": $0.thumbnailURL.absoluteString,
                                        "width": $0.width, "height": $0.height, "size": $0.size, "artist": $0.artist ?? null, "license": $0.license ?? null] as [String: Any] },
                   note: "only image/gif, only URLs on the proxy (upload.wikimedia.org rewritten to https://app.psst.pro/gif/media/…, others dropped), ordered by index, >15 MiB dropped"),
        ],
    ])
}

// MARK: 10 local search

do {
    features.append([
        "feature": 10, "name": "local search",
        "vectors": [
            vector("local_only", kind: "none", type: "none", content: null,
                   note: "no wire format: SQLite FTS5 on the device (diacritics-insensitive, word prefixes, filters room/sender/photos/files/links); rooms with disappearing messages are not indexed; cleared history removed"),
        ],
        "accept": [],
    ])
}

// MARK: 11 clear history

do {
    let marker = HistoryClearedMarker(clearedBeforeTimestamp: ts, clearedBeforeEventID: "$last")
    var index = HistoryClearedIndex()
    index.rooms[groupRoom] = marker
    func parsed(_ json: String) -> Any { HistoryClearedMarker.parse(json).map { obj($0.json) } ?? null }
    features.append([
        "feature": 11, "name": "clear history (only for me / also for the other side)",
        "vectors": [
            vector("history_cleared", kind: "room_account_data", type: HistoryClearedMarker.eventType, content: obj(marker.json),
                   note: "PUT /_matrix/client/v3/user/{userId}/rooms/{roomId}/account_data/eu.macet.psst.history_cleared; hides every event with origin_server_ts <= cleared_before_ts (or that event ID); only moves forward"),
            vector("history_cleared_index", kind: "account_data", type: HistoryClearedIndex.eventType, content: obj(index.json),
                   note: "global hint for rooms not opened yet (max 400 newest); the room account data is the source of truth"),
            vector("also_for_other_side", kind: "http", type: "redact",
                   content: ["method": "PUT", "url": "https://chat.psst.pro/_matrix/client/v3/rooms/!group:psst.pro/redact/$event/psst-hc-<uuid>", "body": [:] as [String: Any]],
                   note: "standard redactions (no reason), batches of 20, wait on 429; others' messages only in 1:1 and only when power levels allow; also writes the marker"),
        ],
        "accept": [
            accept("marker_string_ts", input: obj(#"{"cleared_before_ts":"1764400000000"}"#), result: parsed(#"{"cleared_before_ts":"1764400000000"}"#), note: "missing version = 1"),
            accept("marker_float_ts_bad_event", input: obj(#"{"version":1,"cleared_before_ts":1764400000000.0,"cleared_before_event":"nope"}"#),
                   result: parsed(#"{"version":1,"cleared_before_ts":1764400000000.0,"cleared_before_event":"nope"}"#)),
            accept("marker_empty_unset", input: obj("{}"), result: parsed("{}"), note: "{} = never cleared / reset"),
            accept("index_bad_room", input: obj(#"{"version":1,"rooms":{"x":{"cleared_before_ts":1},"!r:psst.pro":{"cleared_before_ts":2}}}"#),
                   result: obj(HistoryClearedIndex.parse(#"{"version":1,"rooms":{"x":{"cleared_before_ts":1},"!r:psst.pro":{"cleared_before_ts":2}}}"#).json)),
        ],
    ])
}

// MARK: 12 custom contact names

do {
    let pointer = PsstPrivateStoreRecord(roomID: "!private:psst.pro", createdTimestamp: ts)
    let map = PsstNicknameMap(entries: [bob: PsstNicknameEntry(name: "Bobo", timestamp: ts), "@carol:psst.pro": PsstNicknameEntry(name: nil, timestamp: ts - 1000)])
    func decoded(_ json: String, own: String? = me) -> Any {
        PsstNicknameCodec.decode(json, ownUserID: own).map { m in
            m.entries.mapValues { e -> [String: Any] in var v: [String: Any] = ["ts": e.timestamp]; if let n = e.name { v["name"] = n }; return v }
        } ?? null
    }
    let foreign = #"{"type":"m.room.message","sender":"@mallory:psst.pro","content":{"msgtype":"m.notice","body":"x","eu.macet.psst.nicknames":{"version":1,"names":{"@bob:psst.pro":"Hacked"},"updated_ts":1}}}"#
    let plain = #"{"msgtype":"m.notice","body":"x","eu.macet.psst.nicknames":{"version":1,"names":{"@bob:psst.pro":"  Bobík  ","notauser":"x"},"updated_ts":7}}"#
    features.append([
        "feature": 12, "name": "custom contact names (encrypted, synced across my devices)",
        "vectors": [
            vector("private_store_pointer", kind: "account_data", type: PsstContactsEventType.privateStore, content: obj(pointer.encoded()),
                   note: "only the room ID; race: oldest created_ts wins, then smaller room ID. Recognise and HIDE the room by this ID (never by name)."),
            vector("private_room_create", kind: "create_room", type: "createRoom",
                   content: ["name": contactsTr("contacts_store_room_name"), "topic": contactsTr("contacts_store_room_topic"), "encrypted": true, "is_direct": false,
                             "preset": "private_chat", "visibility": "private", "invite": [] as [String]],
                   note: "name = '{app}: súkromné nastavenia' / '{app}: private settings' with {app} = psst in production (psst lab in the lab). Only me; E2EE from creation. A room with >1 active member or not encrypted is unusable (never send names there)."),
            vector("nicknames_snapshot", kind: "message", type: PsstContactsEventType.roomMessage, content: obj(PsstNicknameCodec.messageContentJSON(map)),
                   note: "Megolm-encrypted m.notice in the private room; the WHOLE map each time; entry without name = tombstone (restored original name); merge per user by ts (tie: named wins, then larger name)"),
        ],
        "accept": [
            accept("nicknames_plain_strings", input: obj(plain), result: decoded(plain), note: "string value = name with updated_ts as time; names trimmed; non-MXID keys dropped"),
            accept("nicknames_foreign_sender", input: obj(foreign), result: decoded(foreign), note: "only own events count (null)"),
            accept("pointer_bad", input: obj(#"{"room_id":"private"}"#), result: PsstPrivateStoreRecord.decode(#"{"room_id":"private"}"#).map { obj($0.encoded()) } ?? null),
        ],
    ])
}

let output: [String: Any] = [
    "name": "psst L2 cross-platform test vectors",
    "version": 1,
    "generated_by": "psst-ios r/26.12 codecs (Components/Psst*), scratch generator PsstVectors (swift run), strings en (Bundle.module base), app name fallback psst",
    "conventions": [
        "content": "exact JSON the iOS codec produces (compare as parsed JSON, key order irrelevant) unless the vector's note says ILLUSTRATIVE or NOT codec output",
        "body": "fallback `body` strings that come from Localizable.strings are localized (this file: the packages' English base strings, dates in sk_SK/UTC where noted; Slovak wording is in the sk.lproj files); compare structure, not localized text",
        "accept": "ios_result = what the iOS parser returns for `input` (null = not a psst object → render the standard event / ignore)",
        "state_key": "all psst state events use state_key \"\"",
        "app_name": "{app} in texts = CFBundleDisplayName: \"psst\" in production, \"psst lab\" in the lab",
    ],
    "features": features,
]
let data = try JSONSerialization.data(withJSONObject: output, options: [.prettyPrinted, .sortedKeys, .withoutEscapingSlashes])
let path = CommandLine.arguments.dropFirst().first { !$0.hasPrefix("-") && !$0.hasPrefix("(") } ?? "psst-l2-vectors-v1.json"
try data.write(to: URL(fileURLWithPath: path))
print("wrote \(path) (\(data.count) bytes)")
