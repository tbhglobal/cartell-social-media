import json, sys
C = sys.argv[1]
T = "/Users/tedboulhosn/Documents/Claude/Projects/CarTell.tv/Reels/_tiles/w50"
ACC = {
 'bikefinder': ('7a1b5eff-3026-4988-b5fd-5e42c8489b1c', '32a573bb-697e-4c12-b64a-290a5991bbfc'),
 'caravanscout': ('87db4aca-36a7-4fb1-a590-9e2a143fb42a', 'dfde87f1-42e7-4ae6-b4b5-91c9d38e75df'),
 'cartell': ('b1c2cd22-2fce-4027-91b9-2dbc6e129545', 'a3361798-cb41-46cf-8545-25b50e21a6fc'),
 'ebikefinder': ('982e3b99-127f-460b-95c6-d82a689efadc', 'd11766da-8e25-43c6-9cea-1c2e81264272'),
 'evibe': ('dfe6d125-63b5-46f6-abf4-9b69d29375ad', '3e927b65-717a-45f9-9284-4faed0091d8e'),
 'platesnob': ('e98d115c-09ce-4c5f-bf24-4c5d3df31147', '93edf175-8014-417f-884d-b1fa7941e66f'),
 'pramkin': ('8bbd00e2-9b5c-4893-b2cc-295c843e7926', '162784a0-7283-4ea7-a878-6dba86e08d70'),
 'ridefinder': ('ace75e80-c5ea-41f9-a568-867d9baddf1a', '5919f089-e69f-47cb-ba1b-2ee465ccb995'),
 'scootfinder': ('a37d721b-3834-4086-b12d-cf25e2e146c0', '5649f5ce-3f06-4d07-83dc-1e02e66ad18c'),
 'tinywhips': ('bfa8b5d2-ad84-4ecf-804c-e1f9b2f8f5c5', None),
}
NET = {'evibe': 'wattsup'}
TIMES = {'am': '2026-12-10 22:00', 'pm': '2026-12-11 07:30'}
PS = {'am': '2026-12-11 05:00', 'pm': '2026-12-11 15:00'}
AUD = {
 'bikefinder': 'both bikes whole (bars, stem, fork, wheels, chain, pedals, saddle), wheels clear of chip; Canyon AU prices checked 6 Dec by agent, recheck Outlet stock',
 'caravanscout': 'am van whole on white; pm typographic, NSW sway advice checked 6 Dec',
 'cartell': 'press image of exact model, whole vehicle, variant named in caption; figures vs cartell.tv and brand AU site 6 Dec; IG tag verified via Business Discovery 6 Dec',
 'ebikefinder': 'bike whole (bars, stem, fork, wheels, chainring, chain, pedals, saddle) on white; Reid AU price checked 6 Dec, recheck sale price on the day',
 'evibe': 'real credited photo, no plates legible; figures vs CER (am) and ACCC 4 Dec report (pm, recheck 11 Dec)',
 'platesnob': 'typographic tile, text legible, no venues, no AI food',
 'pramkin': 'pram whole on white, no children; Thule and Cybex AU pages checked 6 Dec',
 'ridefinder': 'real credited photo of the named place (CC BY-SA), helmets on riders; facts vs ridefinder.au 6 Dec',
 'scootfinder': 'scooter whole on white, tyres clear of chip; Segway AU price and Transport Victoria rules checked 6 Dec',
 'tinywhips': 'product whole on white, no children; Little Tacker price and specs checked 6 Dec',
}
def q(s): return '$c$' + s + '$c$'
posts, plans = [], []
for b, (fb, ig) in ACC.items():
    d = json.load(open(f"{T}/{b}/manifest.json"))
    items = d if isinstance(d, list) else d.get('posts', d.get('items', []))
    for e in items:
        if e.get('day') != '2026-12-11': continue
        slot = e['slot']; fn = e['media'][0].split('/')[-1]
        url = f"https://raw.githubusercontent.com/tbhglobal/cartell-social-media/{C}/posts/2026-12-11/{b}/{fn}"
        t = (PS if b == 'platesnob' else TIMES)[slot]
        cfb = e.get('caption_fb') or e.get('caption_facebook'); cig = e.get('caption_ig') or e.get('caption_instagram')
        a = f"full size checked by Roxy 6 Dec: {AUD[b]}; live dupes none (last 20 FB and IG, net 51827 to 51845, 6 Dec)"
        tags = e.get('ig_tags') or []
        posts.append(f"('{fb}','image',{q(cfb)},array['{url}'],'{t}:00+00','queued','roxy','roxy-w50-{b}-2026-12-11-{slot}-facebook',{q(a)},null)")
        if ig:
            tg = "'" + json.dumps([{"username": x} for x in tags]) + "'::jsonb" if tags else 'null'
            posts.append(f"('{ig}','image',{q(cig)},array['{url}'],'{t[:-2]}02:00+00','queued','roxy','roxy-w50-{b}-2026-12-11-{slot}-instagram',{q(a)},{tg})")
        plans.append(f"('{NET.get(b,b)}','2026-12-11','{slot}','image',{q(e['hook'][:120])},'ready',{q('Queued by Roxy 6 Dec daily check (w50)')},'{url}')")
open('ins_posts_1211.sql', 'w').write("insert into sched_posts (account_id,type,caption,media_urls,scheduled_at,status,created_by,idempotency_key,audit,ig_user_tags) values\n" + ",\n".join(posts) + ";\n")
open('ins_plan_1211.sql', 'w').write("insert into sched_plan (network,day,slot,type,hook,status,note,thumb) values\n" + ",\n".join(plans) + ";\n")
print(len(posts), len(plans))
