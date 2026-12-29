"""How each body of law is cited and where it is published."""
import re

STATES = {  # name, other ways to write it
    'us': ('United States', 'us u.s. federal'), 'ak': ('Alaska', 'ak alaska'), 'al': ('Alabama', 'al ala ala. alabama'), 'ca': ('California', 'ca cal cal. calif calif. california'),
    'ct': ('Connecticut', 'ct conn conn. connecticut'), 'de': ('Delaware', 'de del del. delaware'), 'fl': ('Florida', 'fl fla fla. florida'), 'ia': ('Iowa', 'ia iowa'),
    'il': ('Illinois', 'il ill ill. illinois ilcs'), 'ky': ('Kentucky', 'ky ky. kentucky krs kar'), 'me': ('Maine', 'me me. maine mrsa mrs'), 'mn': ('Minnesota', 'mn minn minn. minnesota'),
    'mo': ('Missouri', 'mo mo. missouri csr'), 'mt': ('Montana', 'mt mont mont. montana mca'), 'nc': ('North Carolina', 'nc n.c. ncac ncgs'), 'nd': ('North Dakota', 'nd n.d. ndcc ndac'),
    'nv': ('Nevada', 'nv nev nev. nevada nrs nac'), 'or': ('Oregon', 'oregon ors oar or.'), 'sc': ('South Carolina', 'sc s.c.'), 'sd': ('South Dakota', 'sd s.d. sdcl arsd'),
    'tx': ('Texas', 'tx tex tex. texas'), 'ut': ('Utah', 'ut utah'), 'va': ('Virginia', 'va va. virginia vac'), 'vt': ('Vermont', 'vt vt. vermont vsa'), 'wa': ('Washington', 'wa wash wash. washington rcw wac'),
    'wi': ('Wisconsin', 'wi wis wis. wisconsin'), 'wv': ('West Virginia', 'wv w.va. wva'), 'wy': ('Wyoming', 'wy wyo wyo. wyoming'),
    'ar': ('Arkansas', 'ar ark ark. arkansas a.c.a.'), 'az': ('Arizona', 'az ariz ariz. arizona a.r.s. ars'), 'co': ('Colorado', 'co colo colo. colorado crs c.r.s.'),
    'dc': ('District of Columbia', 'dc d.c. dcmr'), 'ga': ('Georgia', 'ga ga. georgia ocga o.c.g.a.'), 'hi': ('Hawaii', 'hi haw haw. hawaii hrs'), 'id': ('Idaho', 'idaho'),
    'in': ('Indiana', 'ind ind. indiana ic i.c.'), 'ks': ('Kansas', 'ks kan kan. kansas ksa k.s.a.'), 'la': ('Louisiana', 'la la. louisiana'), 'ma': ('Massachusetts', 'ma mass mass. massachusetts mgl g.l. m.g.l.'),
    'md': ('Maryland', 'md md. maryland comar'), 'mi': ('Michigan', 'mi mich mich. michigan mcl'), 'ms': ('Mississippi', 'ms miss miss. mississippi'), 'ne': ('Nebraska', 'ne neb neb. nebraska'),
    'nh': ('New Hampshire', 'nh n.h. rsa'), 'nj': ('New Jersey', 'nj n.j. njsa n.j.s.a. njac'), 'nm': ('New Mexico', 'nm n.m. nmsa nmac'), 'ny': ('New York', 'ny n.y. nycrr'), 'oh': ('Ohio', 'oh ohio orc r.c.'),
    'ok': ('Oklahoma', 'ok okla okla. oklahoma o.s.'), 'pa': ('Pennsylvania', 'pa pa. pennsylvania pa.c.s. pa.cons.'), 'ri': ('Rhode Island', 'ri r.i.'), 'tn': ('Tennessee', 'tn tenn tenn. tennessee tca t.c.a.')}

CODE = {  # {f} is the title or code, {n} the number of the section
    'ak': ('Alaska Stat. § {n}', '{n}'), 'al': ('Ala. Code § {n}', 'Ala. Admin. Code r. {n}'), 'ca': ('Cal. {F} Code § {n}', 'Cal. Code Regs. tit. {f}, § {n}'), 'ct': ('Conn. Gen. Stat. § {n}', 'Conn. Agencies Regs. § {n}'),
    'de': ('Del. Code tit. {f}, § {n}', '{f} Del. Admin. Code {n}'), 'fl': ('Fla. Stat. § {n}', 'Fla. Admin. Code r. {n}'), 'ia': ('Iowa Code § {n}', 'Iowa Admin. Code r. {n}'), 'il': ('{f} ILCS {n}', 'Ill. Admin. Code tit. {f}, § {n}'),
    'ky': ('Ky. Rev. Stat. § {n}', '{f} KAR {n}'), 'me': ('Me. Stat. tit. {f}, § {n}', '{f} Code Me. R. § {n}'), 'mn': ('Minn. Stat. § {n}', 'Minn. R. {n}'), 'mo': ('Mo. Rev. Stat. § {n}', '{f} CSR {n}'), 'mt': ('Mont. Code § {n}', 'Mont. Admin. R. {n}'),
    'nc': ('N.C. Gen. Stat. § {n}', '{n}'), 'nd': ('N.D. Cent. Code § {n}', 'N.D. Admin. Code § {n}'), 'nv': ('Nev. Rev. Stat. § {n}', 'Nev. Admin. Code § {n}'), 'or': ('Or. Rev. Stat. § {n}', 'Or. Admin. R. {n}'),
    'sc': ('S.C. Code § {n}', 'S.C. Code Regs. {n}'), 'sd': ('S.D. Codified Laws § {n}', 'S.D. Admin. R. {n}'), 'tx': ('Tex. {F} Code § {n}', '{f} Tex. Admin. Code § {n}'), 'ut': ('Utah Code § {n}', 'Utah Admin. Code {n}'), 'va': ('Va. Code § {n}', '{f} VAC {n}'),
    'vt': ('Vt. Stat. tit. {f}, § {n}', 'Code Vt. R. {n}'), 'wa': ('Wash. Rev. Code § {n}', 'Wash. Admin. Code § {n}'), 'wi': ('Wis. Stat. § {n}', 'Wis. Admin. Code {n}'), 'wv': ('W. Va. Code § {n}', 'W. Va. Code R. {n}'), 'wy': ('Wyo. Stat. § {n}', '{n} Wyo. Code R.'),
    'ar': ('Ark. Code § {n}', '{f} Code Ark. R. {n}'), 'az': ('Ariz. Rev. Stat. § {n}', 'Ariz. Admin. Code § {n}'), 'co': ('Colo. Rev. Stat. § {n}', '{f} Colo. Code Regs. {n}'), 'dc': ('D.C. Code § {n}', 'D.C. Mun. Regs. tit. {f}, § {n}'),
    'ga': ('Ga. Code § {n}', 'Ga. Comp. R. & Regs. {n}'), 'hi': ('Haw. Rev. Stat. § {n}', 'Haw. Admin. R. § {n}'), 'id': ('Idaho Code § {n}', 'Idaho Admin. Code r. {n}'), 'in': ('Ind. Code § {n}', '{f} Ind. Admin. Code {n}'),
    'ks': ('Kan. Stat. § {n}', 'Kan. Admin. Regs. § {n}'), 'la': ('La. Stat. § {n}', 'La. Admin. Code tit. {f}, § {n}'), 'ma': ('Mass. Gen. Laws ch. {f}, § {n}', '{f} Mass. Code Regs. {n}'),
    'md': ('Md. Code, {F} § {n}', 'Md. Code Regs. {n}'), 'mi': ('Mich. Comp. Laws § {n}', 'Mich. Admin. Code r. {n}'), 'ms': ('Miss. Code § {n}', '{f} Miss. Admin. Code Pt. {p}, R. {r}'), 'ne': ('Neb. Rev. Stat. § {n}', 'Neb. Admin. Code tit. {f}, § {n}'),
    'nh': ('N.H. Rev. Stat. § {n}', 'N.H. Code Admin. R. {n}'), 'nj': ('N.J. Stat. § {n}', 'N.J. Admin. Code § {n}'), 'nm': ('N.M. Stat. § {n}', 'N.M. Code R. § {n}'), 'ny': ('N.Y. {F} § {n}', 'N.Y. Comp. Codes R. & Regs. tit. {f}, § {n}'),
    'oh': ('Ohio Rev. Code § {n}', 'Ohio Admin. Code {n}'), 'ok': ('Okla. Stat. tit. {f}, § {n}', 'Okla. Admin. Code § {f}:{n}'), 'pa': ('{f} Pa. Cons. Stat. § {n}', '{f} Pa. Code § {n}'), 'ri': ('R.I. Gen. Laws § {n}', '{f} R.I. Code R. {n}'),
    'tn': ('Tenn. Code § {n}', 'Tenn. Comp. R. & Regs. {n}')}

FOLDERS = {  # the codes that have a name: how it is cited, and the words of its full name
    'ca/code': {'bpc': ('Bus. & Prof.', 'business professions'), 'ccp': ('Civ. Proc.', 'civil procedure'), 'civ': ('Civ.', 'civil'), 'com': ('Com.', 'commercial'), 'corp': ('Corp.', 'corporations'), 'edc': ('Educ.', 'education'),
                'elec': ('Elec.', 'elections'), 'evid': ('Evid.', 'evidence'), 'fac': ('Food & Agric.', 'food agricultural agriculture'), 'fam': ('Fam.', 'family'), 'fgc': ('Fish & Game', 'fish game'), 'fin': ('Fin.', 'financial'),
                'gov': ("Gov't", 'government gov'), 'hnc': ('Harb. & Nav.', 'harbors navigation'), 'hsc': ('Health & Safety', 'health safety'), 'ins': ('Ins.', 'insurance'), 'lab': ('Lab.', 'labor'), 'mvc': ('Mil. & Vet.', 'military veterans'),
                'pcc': ('Pub. Cont.', 'public contract'), 'pen': ('Penal', 'penal'), 'prc': ('Pub. Res.', 'public resources'), 'prob': ('Prob.', 'probate'), 'puc': ('Pub. Util.', 'public utilities'), 'rtc': ('Rev. & Tax.', 'revenue taxation'),
                'shc': ('Sts. & High.', 'streets highways'), 'uic': ('Unemp. Ins.', 'unemployment insurance'), 'veh': ('Veh.', 'vehicle'), 'wat': ('Water', 'water'), 'wic': ('Welf. & Inst.', 'welfare institutions')},
    'tx/code': {'ag': ('Agric.', 'agriculture'), 'al': ('Alco. Bev.', 'alcoholic beverage'), 'bc': ('Bus. & Com.', 'business commerce'), 'bo': ('Bus. Orgs.', 'business organizations'), 'cp': ('Civ. Prac. & Rem.', 'civil practice remedies'),
                'cr': ('Crim. Proc.', 'criminal procedure'), 'cv': ('Rev. Civ. Stat.', 'civil statutes'), 'ed': ('Educ.', 'education'), 'el': ('Elec.', 'election'), 'es': ('Est.', 'estates'), 'fa': ('Fam.', 'family'), 'fi': ('Fin.', 'finance'),
                'gv': ("Gov't", 'government gov'), 'hr': ('Hum. Res.', 'human resources'), 'hs': ('Health & Safety', 'health safety'), 'i1': ('Ins. (uncodified)', 'insurance'), 'in': ('Ins.', 'insurance'), 'la': ('Lab.', 'labor'),
                'lg': ("Loc. Gov't", 'local government'), 'nr': ('Nat. Res.', 'natural resources'), 'oc': ('Occ.', 'occupations'), 'pe': ('Penal', 'penal'), 'pr': ('Prop.', 'property'), 'pw': ('Parks & Wild.', 'parks wildlife'),
                'sd': ('Spec. Dists.', 'special districts'), 'tn': ('Transp.', 'transportation'), 'tx': ('Tax', 'tax'), 'ut': ('Util.', 'utilities'), 'wa': ('Water', 'water'), 'wl': ('Water Aux.', 'water auxiliary')},
    'ny/code': {'abc': ('Alco. Bev. Cont. Law', 'alcoholic beverage control'), 'abp': ('Aband. Prop. Law', 'abandoned property'), 'aca': ('Arts & Cult. Aff. Law', 'arts cultural affairs'),
                'acg': ("Alt. County Gov't Law", 'alternative county government'), 'agm': ('Agric. & Mkts. Law', 'agriculture markets'), 'bat': ('Bridges & Tunnels N.Y./N.J. Law', 'bridges tunnels'), 'bnk': ('Banking Law', 'banking'),
                'bsc': ('Bus. Corp. Law', 'business corporation bcl'), 'bsw': ('Boxing, Sparring & Wrestling Law', 'boxing sparring wrestling'), 'bvo': ('Ben. Ord. Law', 'benevolent orders'), 'cal': ('Canal Law', 'canal'),
                'can': ('Cannabis Law', 'cannabis'), 'cca': ('N.Y.C. Civ. Ct. Act', 'city civil court'), 'cco': ('Coop. Corps. Law', 'cooperative corporations'), 'cct': ('Cities Tax Enabling Act', 'cities tax'), 'cnt': ('County Law', 'county'),
                'com': ('Econ. Dev. Law', 'economic development commerce'), 'cor': ('Correct. Law', 'correction'), 'cpl': ('Crim. Proc. Law', 'criminal procedure cpl'), 'crc': ('N.Y.C. Crim. Ct. Act', 'city criminal court'),
                'ctc': ('Ct. Cl. Act', 'court claims'), 'cvp': ('C.P.L.R.', 'civil practice rules cplr'), 'cvr': ('Civ. Rights Law', 'civil rights'), 'cvs': ('Civ. Serv. Law', 'civil service'), 'dcd': ('Debt. & Cred. Law', 'debtor creditor'),
                'dea': ('Def. Emerg. Act', 'defense emergency'), 'dom': ('Dom. Rel. Law', 'domestic relations drl'), 'dpn': ('Port of N.Y. Dev. Law', 'development port'), 'edn': ('Educ. Law', 'education'),
                'edp': ('Em. Dom. Proc. Law', 'eminent domain procedure'), 'ehc': ('Expanded Health Care Coverage Act', 'expanded health care coverage'), 'eld': ('Elder Law', 'elder'), 'eln': ('Elec. Law', 'election'),
                'eml': ("Empl'rs Liab. Law", 'employers liability'), 'eng': ('Energy Law', 'energy'), 'env': ('Envtl. Conserv. Law', 'environmental conservation ecl envtl'), 'ept': ('Est. Powers & Trusts Law', 'estates powers trusts eptl'),
                'erl': ('Emerg. Hous. Rent Cont. Law', 'emergency housing rent control'), 'etp': ('Emerg. Tenant Prot. Act', 'emergency tenant protection'), 'exc': ('Exec. Law', 'executive'), 'fct': ('Fam. Ct. Act', 'family court fca'),
                'fdc': ('Facilities Dev. Corp. Act', 'facilities development corporation'), 'fea': ('N.Y.C. Fin. Emerg. Act', 'financial emergency city'), 'fis': ('Fin. Serv. Law', 'financial services'),
                'gas': ("Gen. Ass'ns Law", 'general associations'), 'gbs': ('Gen. Bus. Law', 'general business gbl'), 'gcm': ('General City Model', 'general city model'), 'gcn': ('Gen. Constr. Law', 'general construction'),
                'gct': ('Gen. City Law', 'general city'), 'gmu': ('Gen. Mun. Law', 'general municipal'), 'gob': ('Gen. Oblig. Law', 'general obligations gol'), 'hay': ('High. Law', 'highway'),
                'hhc': ('Health & Hosps. Corp. Act', 'health hospitals corporation'), 'ind': ('Indian Law', 'indian'), 'isc': ('Ins. Law', 'insurance'), 'jud': ('Jud. Law', 'judiciary'), 'lab': ('Lab. Law', 'labor'),
                'leg': ('Legis. Law', 'legislative'), 'leh': ('Local Emerg. Hous. Rent Cont. Act', 'local emergency housing rent control'), 'lfn': ('Local Fin. Law', 'local finance'), 'lie': ('Lien Law', 'lien'),
                'llc': ('Ltd. Liab. Co. Law', 'limited liability company llc'), 'lsa': ('Lost & Strayed Animals Law', 'lost strayed animals'), 'mcf': ('Med. Care Facilities Fin. Agency Act', 'medical care facilities finance agency'),
                'mdw': ('Mult. Dwell. Law', 'multiple dwelling'), 'mha': ('Mun. Hous. Auth. Law', 'municipal housing authorities'), 'mhr': ('Mun. Home Rule Law', 'municipal home rule'), 'mhy': ('Mental Hyg. Law', 'mental hygiene'),
                'mil': ('Mil. Law', 'military'), 'mre': ('Mult. Resid. Law', 'multiple residence'), 'nav': ('Nav. Law', 'navigation'), 'nny': ('New, New York Bond Act', 'new york bond jobs'),
                'npc': ('Not-for-Profit Corp. Law', 'not for profit corporation npcl'), 'nyp': ('Project Fin. Agency Act', 'project finance agency'), 'nyw': ('Wine/Grape Found. Act', 'wine grape foundation'),
                'pab': ('Private Activity Bond Act', 'private activity bond'), 'par': ('Parks Rec. & Hist. Preserv. Law', 'parks recreation historic preservation'), 'pba': ('Pub. Auth. Law', 'public authorities'),
                'pbb': ('Pub. Bldgs. Law', 'public buildings bldgs'), 'pbg': ('Pub. Hous. Law', 'public housing'), 'pbh': ('Pub. Health Law', 'public health'), 'pbl': ('Pub. Lands Law', 'public lands'), 'pbo': ('Pub. Off. Law', 'public officers'),
                'pbs': ('Pub. Serv. Law', 'public service'), 'pcm': ('Police in Certain Muns. Law', 'police certain municipalities'), 'pen': ('Penal Law', 'penal'), 'pep': ('Pers. Prop. Law', 'personal property'),
                'pml': ('Rac. Pari-Mut. Wag. & Breed. Law', 'racing pari mutuel wagering breeding'), 'pny': ('Port of N.Y. Auth. Law', 'port authority'), 'poa': ('Port of Albany Law', 'port albany'),
                'ppd': ('Printing & Pub. Docs. Law', 'printing public documents'), 'ptr': ("P'ship Law", 'partnership'), 'pvh': ('Priv. Hous. Fin. Law', 'private housing finance'), 'rat': ('Rapid Trans. Law', 'rapid transit'),
                'rco': ('Relig. Corp. Law', 'religious corporations'), 'rel': ('Rural Elec. Coop. Law', 'rural electric cooperative'), 'rla': ('Lobbying Act', 'lobbying regulation'),
                'rpa': ('Real Prop. Acts. Law', 'real property actions proceedings rpapl'), 'rpp': ('Real Prop. Law', 'real property rpl'), 'rpt': ('Real Prop. Tax Law', 'real property tax rptl'), 'rrd': ('R.R. Law', 'railroad rr'),
                'rss': ('Retire. & Soc. Sec. Law', 'retirement social security'), 'sap': ('A.P.A. Law', 'state administrative procedure sapa'), 'scc': ('Second Class Cities Law', 'second class cities'),
                'scp': ('Surr. Ct. Proc. Act', 'surrogates court procedure scpa'), 'sct': ('Suffolk County Tax Act', 'suffolk county tax'), 'slg': ("Statute of Local Gov'ts", 'statute local governments'),
                'snh': ('Special Needs Hous. Act', 'special needs housing'), 'sos': ('Soc. Serv. Law', 'social services'), 'stf': ('State Fin. Law', 'state finance'), 'stl': ('State Law', 'state'), 'stt': ('State Tech. Law', 'state technology'),
                'swc': ('Soil & Water Conserv. Dist. Law', 'soil water conservation districts'), 'tax': ('Tax Law', 'tax'), 'tcp': ('Transp. Corps. Law', 'transportation corporations'), 'tra': ('Transp. Law', 'transportation'),
                'try': ('Troy Fin. Act', 'troy'), 'tsf': ('Tobacco Settlement Fin. Corp. Act', 'tobacco settlement financing corporation'), 'twn': ('Town Law', 'town'), 'ucc': ('U.C.C.', 'uniform commercial ucc'),
                'uct': ('Unif. City Ct. Act', 'uniform city court'), 'uda': ('Urb. Dev. Corp. Act', 'urban development corporation'), 'udc': ('Unif. Dist. Ct. Act', 'uniform district court'),
                'udg': ('Urb. Dev. Guar. Fund Act', 'urban development guarantee fund'), 'udr': ('Urb. Dev. & Research Corp. Act', 'urban development research corporation'), 'ujc': ('Unif. Just. Ct. Act', 'uniform justice court'),
                'vat': ('Veh. & Traf. Law', 'vehicle traffic vtl'), 'vaw': ("Vol. Ambul. Workers' Ben. Law", 'volunteer ambulance workers benefit'), 'vet': ("Veterans' Servs. Law", 'veterans services'), 'vil': ('Village Law', 'village'),
                'vol': ('Vol. Fire. Ben. Law', 'volunteer firefighters benefit'), 'wkc': ("Workers' Comp. Law", 'workers compensation'), 'yfa': ('Yonkers Fin. Emerg. Act', 'yonkers financial emergency'),
                'yts': ('Yonkers Income Tax Surcharge Act', 'yonkers income tax surcharge')},
    'md/code': {'ab': ('Alco. Bev.', 'alcoholic beverages cannabis'), 'ag': ('Agric.', 'agriculture'), 'bop': ('Bus. Occ. & Prof.', 'business occupations professions'), 'br': ('Bus. Reg.', 'business regulation'),
                'ca': ("Corps. & Ass'ns", 'corporations associations'), 'cjp': ('Cts. & Jud. Proc.', 'courts judicial proceedings'), 'cl': ('Com. Law', 'commercial'), 'cp': ('Crim. Proc.', 'criminal procedure'),
                'cs': ('Corr. Servs.', 'correctional services'), 'ec': ('Econ. Dev.', 'economic development'), 'ed': ('Educ.', 'education'), 'el': ('Elec. Law', 'election'), 'en': ("Env't", 'environment'), 'et': ('Est. & Trusts', 'estates trusts'),
                'fi': ('Fin. Inst.', 'financial institutions'), 'fl': ('Fam. Law', 'family'), 'gcr': ('Crim. Law', 'criminal'), 'gp': ('Gen. Prov.', 'general provisions'), 'hcd': ('Hous. & Cmty. Dev.', 'housing community development'),
                'hg': ('Health-Gen.', 'health general'), 'ho': ('Health Occ.', 'health occupations'), 'hs': ('Hum. Servs.', 'human services'), 'in': ('Ins.', 'insurance'), 'le': ('Lab. & Empl.', 'labor employment'),
                'lg': ("Local Gov't", 'local government'), 'lu': ('Land Use', 'land use'), 'nr': ('Nat. Res.', 'natural resources'), 'ps': ('Pub. Safety', 'public safety'), 'pu': ('Pub. Util.', 'public utilities'),
                'rp': ('Real Prop.', 'real property'), 'sfp': ('State Fin. & Proc.', 'state finance procurement'), 'sg': ("State Gov't", 'state government'), 'spp': ('State Pers. & Pens.', 'state personnel pensions'),
                'tg': ('Tax-Gen.', 'tax general'), 'tp': ('Tax-Prop.', 'tax property'), 'tr': ('Transp.', 'transportation')},
    'la/code': {'cc': ('Civ. Code', 'civil code'), 'ccp': ('Code Civ. Proc.', 'civil procedure'), 'ccrp': ('Code Crim. Proc.', 'criminal procedure'), 'ce': ('Code Evid.', 'evidence'), 'chc': ('Child. Code', 'children childrens')}}

SITES = {'ak': 'https://www.akleg.gov/basis/statutes.asp', 'al': 'https://alison.legislature.state.al.us/code-of-alabama', 'ca': 'https://leginfo.legislature.ca.gov/faces/codes.xhtml', 'ct': 'https://www.cga.ct.gov/current/pub/titles.htm',
         'de': 'https://delcode.delaware.gov/', 'fl': 'http://www.leg.state.fl.us/statutes/', 'ia': 'https://www.legis.iowa.gov/law/iowaCode', 'il': 'https://www.ilga.gov/legislation/ilcs/ilcs.asp', 'ky': 'https://apps.legislature.ky.gov/law/statutes/',
         'me': 'https://legislature.maine.gov/statutes/', 'mn': 'https://www.revisor.mn.gov/statutes/', 'mo': 'https://revisor.mo.gov/', 'mt': 'https://leg.mt.gov/statute/', 'nc': 'https://www.ncleg.gov/Laws/GeneralStatutes', 'nd': 'https://ndlegis.gov/cencode',
         'nv': 'https://www.leg.state.nv.us/nrs/', 'or': 'https://www.oregonlegislature.gov/bills_laws/Pages/ORS.aspx', 'sc': 'https://www.scstatehouse.gov/code/statmast.php', 'sd': 'https://sdlegislature.gov/Statutes', 'tx': 'https://statutes.capitol.texas.gov/',
         'ut': 'https://le.utah.gov/xcode/code.html', 'va': 'https://law.lis.virginia.gov/', 'vt': 'https://legislature.vermont.gov/statutes/', 'wa': 'https://app.leg.wa.gov/rcw/', 'wi': 'https://docs.legis.wisconsin.gov/statutes', 'wv': 'https://code.wvlegislature.gov/',
         'wy': 'https://wyoleg.gov/StateStatutes',
         'ar': 'https://www.arkleg.state.ar.us/', 'az': 'https://www.azleg.gov/arstitle/', 'co': 'https://leg.colorado.gov/colorado-revised-statutes', 'dc': 'https://code.dccouncil.gov/', 'ga': 'https://www.legis.ga.gov/',
         'hi': 'https://www.capitol.hawaii.gov/', 'id': 'https://legislature.idaho.gov/statutesrules/idstat/', 'in': 'https://iga.in.gov/laws/current/ic/titles/1', 'ks': 'https://www.kslegislature.gov/',
         'la': 'https://legis.la.gov/legis/LawsContents.aspx', 'ma': 'https://malegislature.gov/Laws/GeneralLaws', 'md': 'https://mgaleg.maryland.gov/mgawebsite/Laws/Statutes', 'mi': 'https://www.legislature.mi.gov/',
         'ms': 'https://www.legislature.ms.gov/', 'ne': 'https://nebraskalegislature.gov/laws/browse-statutes.php', 'nh': 'https://gc.nh.gov/rsa/html/', 'nj': 'https://www.njleg.state.nj.us/', 'nm': 'https://nmonesource.com/',
         'ny': 'https://www.nysenate.gov/legislation/laws', 'oh': 'https://codes.ohio.gov/', 'ok': 'https://www.oklegislature.gov/', 'pa': 'https://www.palegis.us/statutes', 'ri': 'https://webserver.rilegislature.gov/Statutes/',
         'tn': 'https://www.tn.gov/', }


def roman(n):
    out = ''
    for v, r in ((50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += r; n -= v
    return out


APART = {'ne/code/ucc': 'Neb. U.C.C. § ', 'hi/code/hhca': "Hawaiian Homes Comm'n Act § ", 'hi/code/hre': 'Haw. R. Evid. ', 'ne/code/appx': 'Neb. Rev. Stat. app. § ', 'hi/code/appx': 'Haw. Rev. Stat. app. § '}


def in_const(xx, f, n):
    """A place in the constitution of a State: `f` is its article or part, `n` the number in it."""
    f, n = re.sub(r'/coarse\d+$', '', f), re.sub(r'^s(?=[A-Z]|preamble|schedule|bill|intro)', '', n)
    if xx == 'ky' and f == 'c': f = ''
    if xx == 'il': f = {'t': 'ts', 'p': 'preamble'}.get(f, f)
    if xx == 'az' and n[:2] == 'pt': f, n = f + '_' + n[2:].partition('-')[0], n.partition('-')[2]
    if xx == 'ga': n = re.sub(r'^([ivxlc]+)-([ivxlc]+)', lambda m: f'{m[1].upper()}, para. {m[2].upper()}', n)
    if xx == 'ia': n = re.sub(r'^[IVXLC]+-(?:D(\d+)-)?', lambda m: f'div. {m[1]}, § ' if m[1] else '', n)
    if xx == 'ma': return ', '.join(['amend.' if f == 'amend' else f.replace('pt-', 'pt. '), re.sub(r'\b(ch|sec|art)\.', r'\1. ', n).replace('-', ', ') if '.' in n else f'art. {n}']).replace('amend., ', 'amend. ')
    names = {'': '', 'schedule': 'schedule', 'sched': 'schedule', 'sch': 'schedule', 'preamble': 'preamble', 'proclamation': 'proclamation', 'lp': 'local provisions', 'amend': 'amend.', 'amd': 'amendments', 'ts': 'transition schedule', 'bor': 'bill of rights',
             'dor': 'declaration of rights', 'ord': 'ordinance', 'pt': 'pt.'}
    m = re.match(r'(schedule|sched|sch|preamble|proclamation|lp|amend|amd|ts|bor|dor|ord|pt|)-?(\d*)$', f)
    if m and (m[1] or not f): at = f'{names[m[1]]} {m[2]}'.strip()
    elif f.startswith('anc-'): at = f'ancillaries, art. {f[4:].upper()}'
    else: a, _, b = re.sub('^art', '', f).partition('_'); at = f'art. {a.upper()}' + (f', pt. {b}' if b and xx in ('me', 'az') else f'-{b}'.upper() if len(b) == 1 or re.fullmatch('[ivx]+', b) else f' ({b})' if b else '')
    return (at + ', ' if at else '') + (n.replace('-', ' ') if n in ('preamble', 'frame', 'vote', 'intro', 'schedule', 'bill-of-rights') or n.startswith('div.') else f'§ {n}')


def cite(i):
    m = re.search(r'~v(\d+)$', i)  # a State can have two sections of one number in force
    if m: return f'{cite(i[:m.start()])} [version {m[1]}]'
    a = i.split('/'); n = a[-1].replace('–', '-'); f = '/'.join(a[2:-1])
    if a[0] == 'us':
        k = a[1]
        if k == 'usc': return f'{a[2]} U.S.C. § {n}'
        if k == 'cfr':
            if n.startswith('app-') or len(a) > 4: return f"{a[2]} C.F.R. " + (f"part {a[3][1:]}, " if a[3] != 'pNone' else '') + re.sub(r'[-_]+', ' ', n.replace('app-', '')) if len(a) > 4 else f'{a[2]} C.F.R. {n}'
            return f'{a[2]} C.F.R. § {n}'
        if k == 'pl':
            n = re.sub(r'^d([A-Z]+)_', r'div. \1, ', n); n = re.sub(r'\bt([IVXLC]+)_', r'title \1, ', n); n = re.sub(r'(^|, )s(?=\d)', r'\1§ ', n)
            return f'Pub. L. {a[2]}-{a[3]}' + (f', {n}' if len(a) > 4 else '')
        if k == 'const':
            m = re.match(r'(art|amdt)(\d+)(?:\.s(\d+))?(.*)', n)
            return 'U.S. Const. ' + (({'art': 'art. ', 'amdt': 'amend. '}[m[1]] + roman(int(m[2])) + (f', § {m[3]}' if m[3] else '') + m[4]) if m else n)
        if k == 'scotus': return f'No. {n} (U.S., October Term {a[2]})'
        if k == 'pres': return {'eo': 'Executive Order ', 'proc': 'Proclamation '}.get(a[2], 'Presidential ' + {'det': 'Determination', 'memo': 'Memorandum', 'notice': 'Notice'}.get(a[2], a[2]) + ' ') + n
        if k == 'fr': return f'Federal Register Doc. {n}'
    if a[1] == 'const': return f'{STATES[a[0]][0]} Const. ' + in_const(a[0], f, n)
    f = re.sub(r'/coarse\d+$', '', f)
    if '/'.join(a[:3]) in APART: return APART['/'.join(a[:3])] + n
    if a[1] == 'admin' and n.lower() == 'sappendix': return f"{CODE[a[0]][1].split(' {')[0].rstrip('§ ')} tit. {f}, appendix" + (' (capitals)' if n == 'sAPPENDIX' else '')
    if a[1] == 'admin' and a[0] in ('ut', 'wi'): n = re.sub(r'^s(?=[A-Z])', '', n)
    fo = FOLDERS.get(f'{a[0]}/{a[1]}', {}).get(f.split('_')[0])
    t = f.upper().replace('_', '-')
    if a[0] == 'nh' and a[1] == 'admin': return 'N.H. Code Admin. R. ' + '-'.join(w.capitalize() for w in f.split('-')) + f' {n}'
    if a[0] == 'la' and fo: return f'La. {fo[0]} art. {n}'
    if a[0] == 'pa' and a[1] == 'code' and re.match(r'\d{4}-', f): return re.sub(r'^Pa\. Act SS(\d+)-(\d+) of (\d+)', r'Pa. Act \2 of \3 (Special Session \1)', f"Pa. Act {f[5:].upper()} of {f[:4]}, § {n}")
    p, _, r = n.partition('-')
    return CODE[a[0]][a[1] == 'admin'].format(f=t, F=fo[0] if fo else t, p=p, r=r or p, n=n.replace('_', '/') if a[0] == 'il' else n.replace('_', ' '))


def link(i):
    a = i.split('/'); n = a[-1].replace('–', '-')
    if a[0] != 'us': return SITES[a[0]]
    k = a[1]
    if k == 'usc': return f'https://uscode.house.gov/us/usc/t{a[2]}/s{n}/'
    if k == 'cfr': return f'https://www.ecfr.gov/current/title-{a[2]}/section-{n}' if len(a) == 4 else f'https://www.ecfr.gov/current/title-{a[2]}'
    if k == 'pl': return f'https://www.govinfo.gov/link/plaw/{a[2]}/public/{a[3]}'
    if k == 'const': return 'https://constitution.congress.gov/constitution/'
    if k == 'scotus': return f'https://www.supremecourt.gov/docket/docketfiles/html/public/{n}.html'
    return f'https://www.federalregister.gov/d/{n}' if k == 'fr' else 'https://www.federalregister.gov/presidential-documents'
