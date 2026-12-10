import json, re, sys, shutil, os
T = "/Users/tedboulhosn/Documents/Claude/Projects/CarTell.tv/Reels/_tiles/w51"
CSM = "/Users/tedboulhosn/.roxy/csm"
H = sys.argv[1] if len(sys.argv) > 1 else None   # media commit hash; omit to just copy files
ACC = {
 ("cartell","facebook"):"b1c2cd22-2fce-4027-91b9-2dbc6e129545", ("cartell","instagram"):"a3361798-cb41-46cf-8545-25b50e21a6fc",
 ("ebikefinder","facebook"):"982e3b99-127f-460b-95c6-d82a689efadc", ("ebikefinder","instagram"):"d11766da-8e25-43c6-9cea-1c2e81264272",
 ("ridefinder","facebook"):"ace75e80-c5ea-41f9-a568-867d9baddf1a", ("ridefinder","instagram"):"5919f089-e69f-47cb-ba1b-2ee465ccb995",
 ("platesnob","facebook"):"e98d115c-09ce-4c5f-bf24-4c5d3df31147", ("platesnob","instagram"):"93edf175-8014-417f-884d-b1fa7941e66f",
 ("tinywhips","facebook"):"bfa8b5d2-ad84-4ecf-804c-e1f9b2f8f5c5",
}
# Adelaide ACDT UTC+10:30; Dubai UTC+4
def utc(day, zone, slot, p):
    import datetime as d
    dt = d.date.fromisoformat(day)
    if zone == "aus":
        if slot == "am": base = d.datetime(dt.year, dt.month, dt.day, 22, 0) - d.timedelta(days=1)
        else: base = d.datetime(dt.year, dt.month, dt.day, 7, 30)
    else:
        base = d.datetime(dt.year, dt.month, dt.day, 5 if slot == "am" else 15, 0)
    if p == "instagram": base += d.timedelta(minutes=2)
    return base.strftime("%Y-%m-%dT%H:%M:%SZ")
WANT = [("cartell","2026-12-12","am"),("cartell","2026-12-13","am"),("cartell","2026-12-16","am"),
        ("ebikefinder","2026-12-16","am"),("ebikefinder","2026-12-16","pm"),
        ("ridefinder","2026-12-16","am"),
        ("tinywhips","2026-12-16","am"),("tinywhips","2026-12-16","pm"),
        ("platesnob","2026-12-16","am"),("platesnob","2026-12-16","pm")]
TAGS = {("cartell","2026-12-12","am"):["renaultau"],("cartell","2026-12-13","am"):["kiaaustralia"],("cartell","2026-12-16","am"):["gwmaustralia"],
        ("ebikefinder","2026-12-16","am"):["bikesonline.aus"],("ebikefinder","2026-12-16","pm"):["bikesonline.aus"]}
BD = "IG tag verified by Business Discovery 11 Dec (net 54603 to 54606)"
AUDIT = {
 "cartell":"full size checked by Roxy 11 Dec: real press image of the exact model, whole vehicle in frame, plate blurred or none, variant noted in caption; price confirmed on brand AU site 11 Dec; "+BD+"; live dupes none (net 54578, 54579)",
 "ebikefinder":"full size checked by Roxy 11 Dec: bike whole on white (bars, stem, fork, wheels, chainring, chain, saddle; Superior shown without pedals as in the retailer image); BikesOnline price read 11 Dec; "+BD+"; live dupes none (net 54580, 54581)",
 "ridefinder":"full size checked by Roxy 11 Dec: real credited CC BY-SA photo of the named place, summer scene, no identifiable riders, text legible; ride page 200; Amy Gillett last live 12 Nov (34 days before post), new angle; live dupes none (net 54586, 54587)",
 "tinywhips":"full size checked by Roxy 11 Dec: ride-on whole on white, no children; retailer price read 11 Dec via page fetch; product page 200; live dupes none (net 54590)",
 "platesnob":"full size checked by Roxy 11 Dec: typographic tile, text legible, no venues, no AI; live dupes none (net 54582, 54583)",
}
def q(s): return "'" + s.replace("'", "''") + "'"
rows=[]; plan=[]; found=set()
for b in ["cartell","ebikefinder","ridefinder","tinywhips","platesnob"]:
    for e in json.load(open(f"{T}/{b}/manifest.json")):
        k = (b, e.get("day"), e.get("slot"))
        if k not in WANT or k in found: continue
        fn = e["media"][0].split("/")[-1]
        if b == "ridefinder" and "oaklands" in fn: continue
        if not fn.startswith(("w51-1212", "w51-1213", "w51-1216")): continue
        found.add(k); day, slot = k[1], k[2]
        dst = f"{CSM}/posts/{day}/{b}"; os.makedirs(dst, exist_ok=True)
        shutil.copy(f"{T}/{b}/out/{fn}", f"{dst}/{fn}")
        print(k, fn)
        if not H: continue
        url = f"https://raw.githubusercontent.com/tbhglobal/cartell-social-media/{H}/posts/{day}/{b}/{fn}"
        fb = e.get("caption_fb") or e.get("caption_facebook"); ig = e.get("caption_ig") or e.get("caption_instagram")
        plats = ["facebook"] if b == "tinywhips" else ["facebook","instagram"]
        zone = "gst" if b == "platesnob" else "aus"
        for p in plats:
            cap = fb if p == "facebook" else ig
            assert cap and not re.search(r"[–—]| - ", cap), (b,day,slot,p)
            tags = TAGS.get(k) if p == "instagram" else None
            tj = "null" if not tags else q(json.dumps([{"username":t} for t in tags]))+"::jsonb"
            key = f"roxy-w51-{b}-{day}-{slot}-{p}"
            rows.append(f"({q(ACC[(b,p)])}::uuid,'image',{q(cap)},array[{q(url)}],{q(utc(day,zone,slot,p))}::timestamptz,'queued','roxy',{q(key)},{tj},{q(AUDIT[b])})")
        plan.append(f"({q(b)},{q(day)}::date,{q(slot)},'image',{q(e['hook'][:120])},'ready',{q('Queued by Roxy 11 Dec daily check (w51)')},{q(url)})")
print("missing", [w for w in WANT if w not in found])
if H:
    sql = "insert into sched_posts (account_id,type,caption,media_urls,scheduled_at,status,created_by,idempotency_key,ig_user_tags,audit) values\n" + ",\n".join(rows) + "\non conflict (idempotency_key) do nothing;\n"
    sql += "insert into sched_plan (network,day,slot,type,hook,status,note,thumb) values\n" + ",\n".join(plan) + "\non conflict (network,day,slot) do update set type=excluded.type, hook=excluded.hook, status=excluded.status, note=excluded.note, thumb=excluded.thumb, updated_at=now();\n"
    open(f"{CSM}/sql/2026-12-11/ins_1211.sql","w").write(sql)
    print(len(rows), len(plan))
