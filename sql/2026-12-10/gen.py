import json, re
T = "/Users/tedboulhosn/Documents/Claude/Projects/CarTell.tv/Reels/_tiles/w51"
B = "https://raw.githubusercontent.com/tbhglobal/cartell-social-media/88c75722a5fc4307bf6dd0775bf58bbafadaf029/posts/2026-12-15"
ACC = {
 ("cartell","facebook"):"b1c2cd22-2fce-4027-91b9-2dbc6e129545", ("cartell","instagram"):"a3361798-cb41-46cf-8545-25b50e21a6fc",
 ("ebikefinder","facebook"):"982e3b99-127f-460b-95c6-d82a689efadc", ("ebikefinder","instagram"):"d11766da-8e25-43c6-9cea-1c2e81264272",
 ("ridefinder","facebook"):"ace75e80-c5ea-41f9-a568-867d9baddf1a", ("ridefinder","instagram"):"5919f089-e69f-47cb-ba1b-2ee465ccb995",
 ("platesnob","facebook"):"e98d115c-09ce-4c5f-bf24-4c5d3df31147", ("platesnob","instagram"):"93edf175-8014-417f-884d-b1fa7941e66f",
 ("tinywhips","facebook"):"bfa8b5d2-ad84-4ecf-804c-e1f9b2f8f5c5",
}
TIMES = {
 ("aus","am","facebook"):"2026-12-14T22:00:00Z", ("aus","am","instagram"):"2026-12-14T22:02:00Z",
 ("aus","pm","facebook"):"2026-12-15T07:30:00Z", ("aus","pm","instagram"):"2026-12-15T07:32:00Z",
 ("gst","am","facebook"):"2026-12-15T05:00:00Z", ("gst","am","instagram"):"2026-12-15T05:02:00Z",
 ("gst","pm","facebook"):"2026-12-15T15:00:00Z", ("gst","pm","instagram"):"2026-12-15T15:02:00Z",
}
TAGS = {("cartell","am"):["bydautoaustralia"], ("cartell","pm"):["mercedesbenzau"], ("ebikefinder","am"):["reidcycles"], ("ebikefinder","pm"):["reidcycles"]}
AUDIT = {
 "cartell":"full size checked by Roxy 10 Dec: real press image or brand render of the exact model, whole vehicle in frame, plate blurred, variant noted in caption; figures vs cartell.tv article 10 Dec; IG tag verified by Business Discovery (net 54083/54084); live dupes none (net 54066, 54067)",
 "ebikefinder":"full size checked by Roxy 10 Dec: bike whole on white (bars, stem, fork, wheels, chainring, belt or chain, pedals, saddle); Reid price read 10 Dec; @reidcycles verified (net 54085); live dupes none (net 54068, 54069)",
 "ridefinder":"full size checked by Roxy 10 Dec: real credited CC photo of the named place, no riders shown, summer scene, text legible; ride page 200; live dupes none (net 54074, 54075)",
 "tinywhips":"full size checked by Roxy 10 Dec: ride-on whole on white, no children; retailer price read 10 Dec; product page 200; live dupes none (net 54078)",
 "platesnob":"full size checked by Roxy 10 Dec: typographic tile, text legible, no venues, no AI; live dupes none (net 54070, 54071)",
}
def q(s): return "'" + s.replace("'", "''") + "'"
rows=[]; plan=[]
for b in ["cartell","ebikefinder","ridefinder","tinywhips","platesnob"]:
    for e in json.load(open(f"{T}/{b}/manifest.json")):
        if e.get("day")!="2026-12-15": continue
        slot=e["slot"]; fn=e["media"][0].split("/")[-1]; url=f"{B}/{b}/{fn}"
        fb=e.get("caption_fb") or e.get("caption_facebook"); ig=e.get("caption_ig") or e.get("caption_instagram")
        plats=["facebook"] if b=="tinywhips" else ["facebook","instagram"]
        zone="gst" if b=="platesnob" else "aus"
        for p in plats:
            cap = fb if p=="facebook" else ig
            assert cap and not re.search(r"[–—]| - ", cap), (b,slot,p)
            tags = TAGS.get((b,slot)) if p=="instagram" else None
            tj = "null" if not tags else q(json.dumps([{"username":t} for t in tags]))+"::jsonb"
            key=f"roxy-w51-{b}-2026-12-15-{slot}-{p}"
            rows.append(f"({q(ACC[(b,p)])}::uuid,'image',{q(cap)},array[{q(url)}],{q(TIMES[(zone,slot,p)])}::timestamptz,'queued','roxy',{q(key)},{tj},{q(AUDIT[b])})")
        plan.append(f"({q(b)},'2026-12-15'::date,{q(slot)},'image',{q(e['hook'][:120])},'ready',{q('Queued by Roxy 10 Dec daily check (w51)')},{q(url)})")
sql = "insert into sched_posts (account_id,type,caption,media_urls,scheduled_at,status,created_by,idempotency_key,ig_user_tags,audit) values\n" + ",\n".join(rows) + "\non conflict (idempotency_key) do nothing;\n"
sql += "insert into sched_plan (network,day,slot,type,hook,status,note,thumb) values\n" + ",\n".join(plan) + "\non conflict (network,day,slot) do update set type=excluded.type, hook=excluded.hook, status=excluded.status, note=excluded.note, thumb=excluded.thumb, updated_at=now();\n"
open("/Users/tedboulhosn/.roxy/csm/sql/2026-12-10/ins_1215.sql","w").write(sql)
print(len(rows), len(plan))
