from models import Site

SITES: list[Site] = [
    Site(
        id="eniro",
        name="Eniro",
        domain="eniro.se",
        removal_email="gdpr@eniro.com",
        removal_method="email",
        difficulty="medium",
        days_until_done=14,
        notes="Svarar normalt inom 2 veckor. Kräver fullständigt namn och personnummer."
    ),
    Site(
        id="hitta",
        name="Hitta.se",
        domain="hitta.se",
        removal_email="kundservice@hitta.se",
        removal_method="email",
        difficulty="medium",
        days_until_done=14,
        notes="Formulär finns på sajten men mail fungerar lika bra."
    ),
    Site(
        id="ratsit",
        name="Ratsit",
        domain="ratsit.se",
        removal_email="kundservice@ratsit.se",
        removal_method="email",
        difficulty="hard",
        days_until_done=30,
        notes="Hävdar YGL/TF-skydd (pressfrihet). Kräver uppföljning. Max 30 dagar per GDPR men kan dra ut."
    ),
    Site(
        id="mrkoll",
        name="Mr Koll",
        domain="mrkoll.se",
        removal_email="hej@nusvar.se",
        removal_method="email",
        difficulty="medium",
        days_until_done=21,
        notes="Nusvar AB driver Mr Koll. Svarar men kan vara långsamma."
    ),
    Site(
        id="merinfo",
        name="Merinfo",
        domain="merinfo.se",
        removal_email="info@merinfo.se",
        removal_method="email",
        difficulty="easy",
        days_until_done=7,
        notes="Svarar snabbt på GDPR-förfrågningar."
    ),
    Site(
        id="birthday",
        name="Birthday.se",
        domain="birthday.se",
        removal_email="info@birthday.se",
        removal_method="email",
        difficulty="easy",
        days_until_done=7,
        notes="Enkelt att ta bort från. Svarar inom en vecka."
    ),
    Site(
        id="upplysning",
        name="Upplysning.se",
        domain="upplysning.se",
        removal_email="gdpr@upplysning.se",
        removal_method="email",
        difficulty="medium",
        days_until_done=14,
    ),
    Site(
        id="allabolag",
        name="Allabolag.se",
        domain="allabolag.se",
        removal_email="info@allabolag.se",
        removal_method="email",
        difficulty="easy",
        days_until_done=10,
        notes="Primärt bolagsinfo men kan innehålla personuppgifter."
    ),
    Site(
        id="foretagsfakta",
        name="Företagsfakta",
        domain="foretagsfakta.se",
        removal_email="info@foretagsfakta.se",
        removal_method="email",
        difficulty="easy",
        days_until_done=10,
    ),
    Site(
        id="birthday2",
        name="Vem bor här",
        domain="vembodhar.se",
        removal_email="kontakt@vembodhar.se",
        removal_method="email",
        difficulty="easy",
        days_until_done=7,
    ),
]

SITES_BY_ID = {site.id: site for site in SITES}
