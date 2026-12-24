from run import *
P=[gen.make(k,l,'demo')[0]['sw'] for k,l in(('ledger',12),('bug',3),('plan',4))]
r=ask('Translate these three Swahili texts literally into English. Keep any ambiguity or awkwardness; after each, list phrases that are ungrammatical or ambiguous.\n\n'+'\n\n=====\n\n'.join(P),'sonnet'); print(r.get('text'),r['err'])
