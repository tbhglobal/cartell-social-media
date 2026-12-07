import json, re, sys
C = sys.argv[1]
R = 'https://raw.githubusercontent.com/tbhglobal/cartell-social-media/%s/posts/2026-12-13/' % C
P = '/Users/tedboulhosn/Documents/Claude/Projects/CarTell.tv/Reels/_tiles/w50/'
ACC = {
 ('cartell','facebook'):'b1c2cd22-2fce-4027-91b9-2dbc6e129545',('cartell','instagram'):'a3361798-cb41-46cf-8545-25b50e21a6fc',
 ('ebikefinder','facebook'):'982e3b99-127f-460b-95c6-d82a689efadc',('ebikefinder','instagram'):'d11766da-8e25-43c6-9cea-1c2e81264272',
 ('bikefinder','facebook'):'7a1b5eff-3026-4988-b5fd-5e42c8489b1c',('bikefinder','instagram'):'32a573bb-697e-4c12-b64a-290a5991bbfc',
 ('ridefinder','facebook'):'ace75e80-c5ea-41f9-a568-867d9baddf1a',('ridefinder','instagram'):'5919f089-e69f-47cb-ba1b-2ee465ccb995',
 ('scootfinder','facebook'):'a37d721b-3834-4086-b12d-cf25e2e146c0',('scootfinder','instagram'):'5649f5ce-3f06-4d07-83dc-1e02e66ad18c',
 ('evibe','facebook'):'dfe6d125-63b5-46f6-abf4-9b69d29375ad',('evibe','instagram'):'3e927b65-717a-45f9-9284-4faed0091d8e',
 ('caravanscout','facebook'):'87db4aca-36a7-4fb1-a590-9e2a143fb42a',('caravanscout','instagram'):'dfde87f1-42e7-4ae6-b4b5-91c9d38e75df',
 ('tinywhips','facebook'):'bfa8b5d2-ad84-4ecf-804c-e1f9b2f8f5c5',
 ('pramkin','facebook'):'8bbd00e2-9b5c-4893-b2cc-295c843e7926',('pramkin','instagram'):'162784a0-7283-4ea7-a878-6dba86e08d70',
 ('platesnob','facebook'):'e98d115c-09ce-4c5f-bf24-4c5d3df31147',('platesnob','instagram'):'93edf175-8014-417f-884d-b1fa7941e66f',
}
TIME = {('am','facebook'):'2026-12-12 22:00:00+00',('am','instagram'):'2026-12-12 22:02:00+00',
        ('pm','facebook'):'2026-12-13 07:30:00+00',('pm','instagram'):'2026-12-13 07:32:00+00'}
TPS = {('am','facebook'):'2026-12-13 05:00:00+00',('am','instagram'):'2026-12-13 05:02:00+00',
       ('pm','facebook'):'2026-12-13 15:00:00+00',('pm','instagram'):'2026-12-13 15:02:00+00'}
TAGS = {('cartell','am'):'geely.auto.australia',('cartell','pm'):'hondaaustralia',('bikefinder','am'):'reidcycles',('bikefinder','pm'):'reidcycles'}
EXTRA = {'evibe':' Real plate on the Model 3 blurred by Roxy (v2).','cartell':' Real press image of the exact model, whole vehicle, grade not specified in caption.'}
rows = []
for b in ['cartell','ebikefinder','bikefinder','ridefinder','scootfinder','evibe','caravanscout','tinywhips','pramkin','platesnob']:
    m = json.load(open(P + b + '/manifest.json'))
    items = m if isinstance(m, list) else m.get('posts', m.get('items', []))
    for e in items:
        if str(e.get('day')) != '2026-12-13': continue
        slot = e['slot']; f = e['media'][0].split('/')[-1]
        if b == 'evibe': f = f.replace('.jpg', '-v2.jpg')
        url = R + b + '/' + f
        plats = ['facebook'] if b == 'tinywhips' else ['facebook', 'instagram']
        for pl in plats:
            cap = e.get('caption_' + ('fb' if pl == 'facebook' else 'ig')) or e.get('caption_' + pl)
            assert cap and '$cap$' not in cap
            assert not re.search(r'[–—]| - ', cap), (b, slot, pl)
            t = (TPS if b == 'platesnob' else TIME)[(slot, pl)]
            tag = TAGS.get((b, slot)) if pl == 'instagram' else None
            tagsql = "'[{\"username\": \"%s\"}]'::jsonb" % tag if tag else 'null'
            audit = ('full size checked by Roxy 8 Dec 2026 (subject whole, chip clear, text legible, no dashes); '
                     'live dupes none vs last 20 FB and IG posts (net 52942 to 52960, 8 Dec); facts and prices from brand agent sources checked 8 Dec, '
                     'Reid and Little Tacker prices re-read by Roxy 8 Dec; media csm %s.%s%s Built w50, 13 Dec top up.'
                     % (C[:7], EXTRA.get(b, ''), (' IG tag %s verified via Business Discovery (net 52963 to 52965).' % tag) if tag else ''))
            key = 'roxy-w50-%s-2026-12-13-%s-%s' % (b, slot, pl)
            rows.append("('%s','image',$cap$%s$cap$,array['%s'],'%s','queued','roxy','%s',%s,$cap$%s$cap$)" % (ACC[(b, pl)], cap, url, t, key, tagsql, audit))
sql = ('insert into sched_posts (account_id,type,caption,media_urls,scheduled_at,status,created_by,idempotency_key,ig_user_tags,audit) values\n'
       + ',\n'.join(rows) + '\non conflict (idempotency_key) do nothing returning idempotency_key;\n')
open('/Users/tedboulhosn/.roxy/csm/sql/2026-12-08/ins_posts_1213.sql', 'w').write(sql)
print(len(rows), 'rows')
