import json, re, sys, shutil, os
T = "/Users/tedboulhosn/Documents/Claude/Projects/CarTell.tv/Reels/_tiles/w51"
CSM = "/Users/tedboulhosn/.roxy/csm"
H = sys.argv[1] if len(sys.argv) > 1 else None
ACC = {("bikefinder","facebook"):"7a1b5eff-3026-4988-b5fd-5e42c8489b1c",("bikefinder","instagram"):"32a573bb-697e-4c12-b64a-290a5991bbfc",
 ("caravanscout","facebook"):"87db4aca-36a7-4fb1-a590-9e2a143fb42a",("caravanscout","instagram"):"dfde87f1-42e7-4ae6-b4b5-91c9d38e75df",
 ("pramkin","facebook"):"8bbd00e2-9b5c-4893-b2cc-295c843e7926",("pramkin","instagram"):"162784a0-7283-4ea7-a878-6dba86e08d70",
 ("scootfinder","facebook"):"a37d721b-3834-4086-b12d-cf25e2e146c0",("scootfinder","instagram"):"5649f5ce-3f06-4d07-83dc-1e02e66ad18c",
 ("wattsup","facebook"):"dfe6d125-63b5-46f6-abf4-9b69d29375ad",("wattsup","instagram"):"3e927b65-717a-45f9-9284-4faed0091d8e"}
# (folder, network, day, file, manifest key prefix)
PICK = [("bikefinder","bikefinder","2026-12-14","w51-1214-giant-tcr-advanced-1-pc-vs-propel-advanced-1.jpg","w51-1214-giant-tcr"),
        ("caravanscout","caravanscout","2026-12-14","w51-1214-caravanscout-cape-hillsborough-no-generators.jpg","w51-1214-caravanscout-cape"),
        ("evibe","wattsup","2026-12-14","w51-1214-evs-still-need-a-yearly-service.jpg","w51-1214-evs-still"),
        ("pramkin","pramkin","2026-12-14","w51-1214-bugaboo-dragonfly.jpg","w51-1214-bugaboo-dragonfly"),
        ("scootfinder","scootfinder","2026-12-14","w51-1214-scootfinder-inmotion-air-499.jpg","w51-1214-scootfinder-inmotion"),
        ("bikefinder","bikefinder","2026-12-17","w51-1214-giant-fastroad-ar-advanced-1-vs-2-pm-v2.jpg","w51-1214-giant-fastroad"),
        ("pramkin","pramkin","2026-12-17","w51-1214-bugaboo-fox-5-renew.jpg","w51-1214-bugaboo-fox"),
        ("scootfinder","scootfinder","2026-12-17","w51-1214-scootfinder-segway-max-g3-24kg.jpg","w51-1214-scootfinder-segway")]
AUD = {
 "bikefinder":"full size checked by Roxy 11 Dec: both bikes whole on white (bars, stem, fork, wheels, chainring, chain, saddle), text legible; Giant AU RRP page read 11 Dec; live dupes none (net 54574, 54575); tier 3 weekly slot (two a week since 9 Dec)",
 "caravanscout":"full size checked by Roxy 11 Dec: real credited CC BY-SA photo of Cape Hillsborough, no people, text legible; live dupes none (net 54576, 54577); tier 3 weekly slot",
 "wattsup":"full size checked by Roxy 11 Dec: real credited CC BY-SA photo, whole car, no plate visible, generic EV not a named place; energy.gov.au source; live dupes none (net 54591, 54592); tier 3 weekly slot",
 "pramkin":"full size checked by Roxy 11 Dec: pram whole on white, no children; Bugaboo AU price 9 Dec, recheck in 48h window; live dupes none (net 54584, 54585); tier 3 weekly slot",
 "scootfinder":"full size checked by Roxy 11 Dec: scooter whole on white, tyres clear of chip; retailer price read 9 to 11 Dec (Inmotion Air $499 confirmed 11 Dec); live dupes none (net 54588, 54589); tier 3 weekly slot"}
def q(s): return "'" + s.replace("'", "''") + "'"
rows=[]; plan=[]
for folder, net, day, fn, pre in PICK:
    man = json.load(open(f"{T}/{folder}/manifest.json"))
    e = [x for x in man if x["media"][0].split("/")[-1].startswith(pre)][0]
    dst = f"{CSM}/posts/{day}/{folder}"; os.makedirs(dst, exist_ok=True)
    shutil.copy(f"{T}/{folder}/out/{fn}", f"{dst}/{fn}")
    if not H: print(net, day, fn, "|", e.get("hook")); continue
    url = f"https://raw.githubusercontent.com/tbhglobal/cartell-social-media/{H}/posts/{day}/{folder}/{fn}"
    fb = e.get("caption_fb") or e.get("caption_facebook"); ig = e.get("caption_ig") or e.get("caption_instagram")
    import datetime as d
    dd = d.date.fromisoformat(day); base = d.datetime(dd.year, dd.month, dd.day, 22, 0) - d.timedelta(days=1)
    for p in ["facebook","instagram"]:
        cap = fb if p == "facebook" else ig
        assert cap and not re.search(r"[–—]| - ", cap), (net,day,p)
        t = (base + d.timedelta(minutes=2 if p == "instagram" else 0)).strftime("%Y-%m-%dT%H:%M:%SZ")
        tags = e.get("ig_tags") if p == "instagram" else None
        tags = [x.lstrip("@") for x in tags] if tags else None
        tj = "null" if not tags else q(json.dumps([{"username":x} for x in tags]))+"::jsonb"
        rows.append(f"({q(ACC[(net,p)])}::uuid,'image',{q(cap)},array[{q(url)}],{q(t)}::timestamptz,'queued','roxy',{q(f'roxy-w51-{net}-{day}-am-{p}')},{tj},{q(AUD[net])})")
    plan.append(f"({q(net)},{q(day)}::date,'am','image',{q(e['hook'][:120])},'ready',{q('Queued by Roxy 11 Dec daily check (tier 3 weekly slot)')},{q(url)})")
if H:
    sql = "insert into sched_posts (account_id,type,caption,media_urls,scheduled_at,status,created_by,idempotency_key,ig_user_tags,audit) values\n" + ",\n".join(rows) + "\non conflict (idempotency_key) do nothing;\n"
    sql += "insert into sched_plan (network,day,slot,type,hook,status,note,thumb) values\n" + ",\n".join(plan) + "\non conflict (network,day,slot) do update set type=excluded.type, hook=excluded.hook, status=excluded.status, note=excluded.note, thumb=excluded.thumb, updated_at=now();\n"
    open(f"{CSM}/sql/2026-12-11/ins_tier3.sql","w").write(sql); print(len(rows), len(plan))
