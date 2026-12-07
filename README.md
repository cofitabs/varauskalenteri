# Varauskalenteri

Varauskalenteri on Djangolla tehty verkkosovellus, jolla taloyhtiön asukkaat voivat varata yhteisiä tiloja, esimerkiksi saunavuoron tai pesutuvan. Asukas näkee resurssin viikkonäkymästä vapaat ja varatut vuorot, voi varata vapaan tunnin, perua oman tulevan varauksensa ja viedä varauksen omaan kalenteriinsa .ics-tiedostona.

Ohjelmisto on harjoitustyö Haaga-Helia ammattikorkeakoulun kurssille Ohjelmistokehityksen teknologioita.

<!-- TODO: lisää linkki esittelyvideoon -->
**Esittelyvideo:** _linkki lisätään_

![Viikkonäkymä](docs/viikkonakyma.png)

## Sisällys

- [Tavoitteet](#tavoitteet)
- [Ominaisuudet](#ominaisuudet)
- [Teknologiat](#teknologiat)
- [Tietomalli](#tietomalli)
- [Toteutus](#toteutus)
- [Testaus](#testaus)
- [Asennus ja käyttö](#asennus-ja-käyttö)
- [Tunnetut rajoitukset](#tunnetut-rajoitukset)
- [Opitut asiat](#opitut-asiat)
- [Jatkokehitysideat](#jatkokehitysideat)
- [Tekoälyn käyttö](#tekoälyn-käyttö)
- [Lähteet](#lähteet)

## Tavoitteet

Ilmoitin harjoitustyön aiheeksi Django-sovelluskehykseen tutustumisen pienen varauskalenterisovelluken toteuttamisen testeineen. Opettaja ehdotti myös kalenterimerkinnän 
tuontia kalenterisovellukseen.

Epävirallisina tavoitteinani pidin Djangon perusasioiden oppimista: mallit, näkymät, templatet, lomakkeet, autentikointi ja admin. Samalla halusin vahvistaa myös
Python-osaamistani.

Tarkoituksena oli toteuttaa todellisia varaussääntöjä vastaava logiikka ja niille testit. Halusin myös kokeilla htmx-nimistä Javascript-sovelluskehystä, joka on 
käytännöllinen silloin kun ei tarvita käyttöliittymän puolella monimutkaista logiikkaa tai single page application -rakennetta. 

Halusin saada myös mukaan icalendar-kalenterimerkinnän, joka helpottaa varauksen tallentamista käyttäjän omaan kalenteriin. 

Esikuvana sovellukselle toimi varaus.app -niminen kaupallinen sovellus, jota tarjotaan taloyhtiöille.


## Ominaisuudet

**Asukkaan käytössä olevat toiminnot**

- Rekisteröityminen taloyhtiön kutsukoodilla. Rekisteröityessä valitaan oma asunto.
- Kirjautuminen ja uloskirjautuminen.
- Resurssilista (esim. sauna, pesutupa, kerhohuone).
- Resurssin viikkonäkymä: vapaat, omat, menneet omat, muiden asuntojen ja ei-varattavat vuorot erottuvat väreillä. Varatuissa soluissa näkyy varaavan asunnon tunnus, ei käyttäjän nimeä.
- Viikkojen selaus (edellinen, tämä ja seuraava viikko) ilman koko sivun uudelleenlatausta.
- Varaus klikkaamalla vapaata solua. Varaukseen voi lisätä vapaaehtoisen kuvauksen.
- Oman tulevan varauksen peruminen vahvistuksen kanssa.
- Lista tulevista omista varauksista ja jokaiselle "Add to calendar" -linkki, joka lataa .ics-tiedoston.

**Varaussäännöt**

1. Vuoro alkaa tasatunnilta ja kestää tunnin.
2. Vuoro on tulevaisuudessa.
3. Vuoro on resurssin päivittäisen aikaikkunan sisällä (esim. 7–22).
4. Vuoro on varaushorisontin sisällä (0 = vain kuluva viikko, 1 = myös seuraava jne.).
5. Asunnolla voi olla enintään resurssikohtainen määrä vuoroja kalenteriviikossa (ma–su).

Lisäksi tietokanta estää kaksi varausta samalle resurssille samaan aikaan. Varauksen voi perua kuka tahansa saman asunnon asukas vuoron alkuun asti.

**Ylläpitäjälle** (Django admin)

- Resurssien, asuntojen ja taloyhtiön kutsukoodin hallinta.
- Varausten ja profiilien tarkastelu.

## Teknologiat

Ohjelmointikielenä on käytetty Pythonia, ja sovelluskehyksenä Djangoa, joka tarjoaa ORM:n (object-relational mapping), templatet, lomakkeet, autentikoinnin, ja testityökaluja. Se myös luo automaattisesti admin-paneelin sovelluksen mallien perusteella. Syy Djangon valitsemiseen oli se että siinä on valmiissa paketissa suhteellisen monipuoliset työkalut, mikä parantaa mahdollisuuksia tehdä määräajassa harjoitustyö, joka ei ole aivan suppea. 

Kehitysympäristönä toimi JetBrainsin PyCharm, joka myöskin tarjoaa useita kehitystä helpottavia ominaisuuksia. Siinä on myös Django-templatejen värikoodaus. htmx -Javascript-kehystä olin pitkään halunnut kokeilla, koska joskus on tarvetta kevyelle frontend-ohjelmistokehykselle. Idea UV-virtuaaliympäristön hallintatyökalun käyttöön tuli Djangon perusteita esitelleestä videotutoriaalista.

Käyttöliittymä on tehty palvelimella renderöidyillä Django-templateilla ja omalla CSS:llä. Värit perustuvat [Tailwind CSS:n väripalettiin](https://tailwindcss.com/docs/colors), mutta Tailwindia itseään ei käytetä.
Aiheilmoituksessa mainittiin esimerkkinä Playwright-selaintestit. Ne jäivät pois, koska Djangon omat testityökalut kattoivat varaussäännöt ja näkymät, ja testit ajetaan yhdellä komennolla ilman selaimen asentamista.

| Teknologia | Versio | Käyttötarkoitus |
|---|---|---|
| [Python](https://www.python.org/) | 3.12 | Ohjelmointikieli |
| [Django](https://www.djangoproject.com/) | 6.1 | Ohjelmistokehys |
| [PyCharm](https://www.jetbrains.com/pycharm/)| 2026.3| Integroitu kehitysympäristö (IDE)|
| [SQLite](https://www.sqlite.org/) | 3.45 | Djangon oletustietokanta.|
| [htmx](https://four.htmx.org/) | 4.0.2 | Viikkonäkymän ja peruutuksen päivitys ilman koko sivun latausta.|
| [icalendar](https://icalendar.readthedocs.io/) | 7.3.2 | .ics-tiedoston muodostaminen.|
| [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) | 2.x | `SECRET_KEY` luetaan `.env`-tiedostosta|
| [uv](https://docs.astral.sh/uv/) | 0.13.6 | Python-version, virtuaaliympäristön ja riippuvuuksien hallinta |
| Djangon testikehys (`unittest`) | – | Yksikkö- ja näkymätestit |



## Tietomalli

```mermaid
erDiagram
    USER ||--o| PROFILE : "has"
    APARTMENT ||--o{ PROFILE : "has residents"
    APARTMENT ||--o{ BOOKING : "owns"
    USER ||--o{ BOOKING : "made"
    RESOURCE ||--o{ BOOKING : "is booked in"

    USER {
        int id PK
        string username UK
        string password "hash"
        bool is_active
    }
    PROFILE {
        int id PK
        int user_id FK "unique, CASCADE"
        int apartment_id FK "PROTECT"
    }
    APARTMENT {
        int id PK
        string apartment_code UK "max 10 chars"
    }
    RESOURCE {
        int id PK
        string name UK
        text description
        time time_window_start "default 7:00"
        time time_window_end "default 22:00"
        int booking_window_weeks "0-2"
        int weekly_bookings_limit "1-20"
    }
    BOOKING {
        int id PK
        int resource_id FK "CASCADE"
        int apartment_id FK "PROTECT"
        int user_id FK "PROTECT"
        datetime start "unique with resource_id"
        text description
    }
    HOUSING_COMPANY {
        int id PK
        string name UK
        string invitation_code
    }
```

Keskeiset suunnitteluratkaisut:

- Varaus kuuluu asunnolle, ei käyttäjälle. Viikkokiintiö ja peruutusoikeus koskevat koko asuntoa, kuten taloyhtiöiden varauskirjoissa yleensä. Booking tallentaa silti myös varauksen tehneen käyttäjän vastuukysymyksiä varten.
- Djangon oma User-malli ja erillinen Profile. Asukaskohtainen tieto (asunto) on profiilissa, joten autentikointi toimii Djangon valmiilla mekanismeilla. Ylläpitäjällä ei ole profiilia, eikä hän voi tehdä varauksia.
- PROTECT-poistosääntö käyttäjään ja asuntoon: Käyttäjää tai asuntoa, jolla on varauksia, ei voi poistaa vahingossa. Tilin poistaminen on tarkoitus tehdä deaktivoimalla (is_active = False). Resurssin poisto poistaa sen varaukset    (CASCADE).
- Peruutus poistaa varauksen. Vapautunut vuoro ja viikkokiintiö ovat heti käytettävissä.
- HousingCompany säilyttää kutsukoodin, jonka ylläpitäjä voi vaihtaa adminissa.
- Ajat tallennetaan aikavyöhyketietoisina. Viikkojen rajat ja aikaikkuna lasketaan Suomen ajassa.



## Toteutus

### Viikkonäkymä

Viikkonäkymä on HTML-taulukko. Rivit ovat tunteja ja sarakkeet päiviä. Taulukko valittiin CSS Gridin sijaan, koska data on luonteeltaan taulukkomuotoista ja sarake- ja riviotsikot tekevät siitä saavutettavan ruudunlukijoille. Näkymä hakee viikon varaukset yhdellä kyselyllä ja indeksoi ne alkuajan mukaan sanakirjaan. Funktio slot_state() päättelee kunkin solun tilan (free, own, own-past, booked, unavailable).

### HTMX

Sovellus toimii myös ilman JavaScriptiä: viikkolinkit ovat tavallisia linkkejä ja peruutus tavallinen POST-lomake. HTMX lisätään elementtikohtaisesti `hx-boost`-attribuutilla:

- Viikkolinkit ja peruutuslomake vaihtavat vain #calendar-elementin sisällön.
- Näkymä palauttaa pelkän osapohjan, kun pyynnössä on HX-Request -otsake. `@vary_on_headers("HX-Request")` estää välimuisteja sekoittamasta koko sivua ja osapohjaa.
- Selaimen Back-painike toimii, koska htmx 4 hakee historian palautuksessa koko sivun.
- Peruutus kysyy vahvistuksen (`hx-confirm`).

```mermaid
sequenceDiagram
    actor U as Asukas
    participant B as Selain + htmx
    participant D as Django
    U->>B: Klikkaa × ja vahvistaa
    B->>D: POST /bookings/7/cancel/ (HX-Request: true)
    D->>D: Tarkistaa oikeuden, poistaa varauksen
    D-->>B: 302 → /resources/1/?week=…
    B->>D: GET /resources/1/?week=… (HX-Request: true)
    D-->>B: Osapohja week_calendar.html
    B->>U: Vaihtaa vain #calendar-elementin sisällön
```

### Kalenterivienti (.ics)

Näkymä booking_ics palauttaa oman varauksen iCalendar-muodossa (text/calendar, Content-Disposition: attachment). Ajat kirjoitetaan UTC-muodossa, jolloin tiedostoon ei tarvita aikavyöhykemäärittelyä ja kaikki kalenteriohjelmat tulkitsevat ajan oikein. Tiedoston voi avata Outlookissa tai Apple-kalenterissa, ja Google-kalenteriin sen voi tuoda kohdasta Asetukset -> Tuo ja vie. Ratkaisu toteuttaa opettajan ehdottaman kalenteri-integraation kevyesti, ilman Googlen rajapinta-avaimia.

### Saavutettavuus ja kieli

- Klikattavat solut ja peruutuspainike ovat oikeita linkkejä ja painikkeita, joilla on kuvaava aria-label (esim. "Book Monday 7.12. 10:00").
- Käyttöliittymän tekstit ovat englanniksi, ja ne on merkitty käännettäviksi (`{% translate %}`, `gettext`). Suomenkielinen käännös on suunnitteilla.


## Testaus

Testit ajetaan komennolla:

```bash
uv run python manage.py test bookings
```

Testejä on 26, ja ne on jaettu luokkiin testattavan asian mukaan:

| Luokka | Mitä testataan |
|---|---|
| SlotStateTests | Tyhjän solun tila: vapaa, mennyt, horisontin jälkeen ja rajatapaukset |
| SlotStateBookingTests | Varatun solun tila: oma, oma mennyt, toisen asunnon, käyttäjä ilman profiilia |
| BookingCleanTests | Varaussäännöt 1–5 ja rajatapaukset (esim. aikaikkunan viimeinen vuoro, viimeinen varattava päivä, viikon raja) |
| ViewTests | Kirjautumisvaatimus, toisen asunnon varauksen peruutus (403) ja HTMX-osapohja (+ Vary-otsake) |


Aika kiinnitetään unittest.mock.patch-dekoraattorilla, jotta testit eivät riipu ajopäivästä. Jokainen testi rikkoo vain yhtä sääntöä. Kaikki säännöt nostavat saman ValidationError-virheen, joten testivaraus muodostetaan sallitusta perusvarauksesta muuttamalla vain yhtä asiaa.


## Asennus ja käyttö

Vaatimukset: [uv](https://docs.astral.sh/uv/getting-started/installation/). uv asentaa tarvittaessa myös Python 3.12:n.

```bash
git clone https://github.com/cofitabs/varauskalenteri.git
cd varauskalenteri
uv sync
cp .env.example .env
```

Vaihda `.env`-tiedoston `SECRET_KEY` satunnaiseksi arvoksi. Sen voi luoda komennolla:

```bash
uv run python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Luo tietokanta ja ylläpitäjä ja käynnistä kehityspalvelin:

```bash
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

Alkuasetukset adminissa (http://127.0.0.1:8000/admin/):

1. Lisää **Housing company** ja sille kutsukoodi.
2. Lisää **Apartments**: taloyhtiön asunnot (esim. A 1, A 2, B 3).
3. Lisää **Resources**: esim. Sauna ja Laundry room. Määritä aikaikkuna, horisontti ja viikkokiintiö.

Asukas rekisteröityy osoitteessa http://127.0.0.1:8000/signup/ kutsukoodilla. Resurssilista on osoitteessa http://127.0.0.1:8000/resources/.

## Tunnetut rajoitukset

- GDPR: vanhojen varausten säilytysaikaa ei ole toteutettu.
- Viime hetken peruutukset: peruutuksista ei jää lokia, joten toistuvaa varaamista ja perumista ei voi seurata.
- Kutsukoodi: arvausyrityksiä ei rajoiteta, koodi on kirjainkokoriippuvainen, eikä sähköpostia vahvisteta.
- Yksi taloyhtiö: sovellus palvelee yhtä taloyhtiötä.
- Ilman JavaScriptiä: peruutus ei kysy vahvistusta.
- HTMX-virhetilanteet: jos peruutus epäonnistuu, virhesivu näkyy kalenterin paikalla, kunnes sivu ladataan uudelleen. Samoin vanhentunut istunto näyttää kirjautumissivun kalenterin paikalla.
- Fokus katoaa viikon vaihdon jälkeen.
- Mobiili: viikkonäkymää pitää vierittää sivusuunnassa.
- .ics-tiedosto ei päivity: peruttu varaus jää käyttäjän kalenteriin.
- Sovellus on konfiguroitu kehityskäyttöön (DEBUG = True, SQLite). Tuotantokäyttö vaatisi Djangon deployment checklist -listan läpikäynnin.

## Opitut asiat

Opin harjoitustyön teossa Djangon asentamisen uv-työkalun avulla ja Django-projektin perustamisen. Django-projektin rakenteesta opin eri osien jakamisen kansioihin, kuinka mallit määrittävät tietokannan rakenteen ja datan validointi clean-metodissa, migraatiot, näkymät, templatet lomakkeet ja testit. Pythonin päivämäärien ja kellonaikojen käsittely oli projektissa keskeisessä osassa, samoin aikavyöhykkeen käyttö datetime-olioissa. Django-templateista opin myös miten sovelluksen käyttöliittymän internationalisoinnin mm. translate-tageilla, vaikka en ehtinytkään tekemään suomennosta.

Djangon autentikointi ja rekisteröityminen tuli tutuksi ja pääsin kokeilemaan myös transaktion käyttöä.
Testausksessa opin TestCase-luokan ja setUpTestData.metodin käyttöä ja rajatapausten testaamista. HTMX:stä opin progressive enhancement -periaatteet eli lisätään toimintoja siten että ne eivät ole riippuvaisia Javascriptin 
päälläolosta selaimessa. 

HTMX:ää opin pintaraapaisun verran, esimerkiksi käyttöönotto CDN:n kautta progressiivinen parantaminen, hx-boost-attribuutin käyttö sekä HTTP-otsakkeiden (HX-Request, Vary, Content-Disposition) merkitys.

iCalendar-kirjaston käyttöä oli harjoiteltu kurssilla aikaisemmin, tällä kertaa tein ics-tiedoston luomisen Pythonilla.

CSS:stä opin, CSS-muuttujien käyttöä, sijoittelua (position), ja saavutettavuuden huomioon ottamista (kontrastit, aria-label, fokus).

Opin myös UV:n käyttöä Python-projektin hallinnassa, ja paikallisen palvelimen käynnistämisessä.

## Jatkokehitysideoita

- Suomenkielinen käännös ja kielivalitsin (käyttöliittymän tekstit on jo merkitty käännettäviksi templateissa).
- Peruutusloki, josta ylläpitäjä näkisi toistuvat viime hetken peruutukset.
- Mobiilille päivänäkymä viikkonäkymän rinnalle.
- Siisti virheilmoitus samanaikaisille varauksille ja HTMX-virheiden käsittely.
- Tilattava kalenterisyöte (webcal + henkilökohtainen salainen tunniste), joka päivittyisi automaattisesti myös peruutusten jälkeen, tai Google Calendar API -integraatio.
- Selaintestit (Playwright).
- Kutsukoodin arvausyritysten rajoitus ja sähköpostivahvistus.
- Usean taloyhtiön tuki.
- Tuotantoon vienti (esim. PostgreSQL, Djangon DEBUG-tila pois päältä).
- HTMX:n asentaminen osaksi projektia


## Lähteet

Tietolähteinä sovelluksen kehityksessä on käytetty mm. Django-dokumentaatiota, Web-tutoriaaleja (Django Project, MDN, Geeks For Geeks) Tech with Timin Learn Django in 20 minutes -videotutoriaalia.
Työjärjestyksessä sekä testitapausten ja validointisääntöjen suunnittelussa käytetty apuna Claude Opus 5.5 -kielimallia. Koodi on kuitenkin kirjoitettu itse.


