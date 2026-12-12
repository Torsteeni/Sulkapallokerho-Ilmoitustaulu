# Sulkapallokerhon ilmoitustaulu

## Sovelluksen ominaisuudet:

* Käyttäjä pystyy luomaan tunnuksen ja kirjautumaan sisään sovellukseen sekä vaihtamaan omaa pelitasoaan.
* Käyttäjä pystyy lisäämään sovellukseen omia ilmoituksia tulevista sulkapallotapahtumista. Lisäksi käyttäjä pystyy muokkaamaan ja poistamaan lisäämiään ilmoituksia. Poistaminen varmistetaan erillisellä vahvistussivulla.
* Käyttäjä näkee sovellukseen lisätyt ilmoitukset uusimmasta vanhimpaan, kymmenen kerrallaan. Käyttäjä näkee sekä itse lisäämänsä että muiden käyttäjien lisäämät ilmoitukset.
* Käyttäjä pystyy etsimään ilmoituksia tapahtumapäivän tai aikavälin perusteella.
* Käyttäjä pystyy ilmoittautumaan eri tapahtumiin ja lisäämään ilmoittautumiseen kommentin. Menneisiin tapahtumiin ei voi enää ilmoittautua.
* Sovelluksessa on käyttäjäsivut, jotka näyttävät jokaisesta käyttäjästä tilastoja ja käyttäjän lisäämät ilmoitukset.
* Ilmoituksille on valittavissa useampia luokitteluja (taitotaso ja pelimuoto). Luokittelut on määritelty tietokannassa, ja käyttäjä voi valita jokaisen luokittelun kohdalla yhden tai useamman vaihtoehdon.

Ilmoituksiin ei ole keskustelutoimintoa. Ilmoittautumisen kommentti on ainoa vapaamuotoinen viesti.

## Käytetyt teknologiat:

| Teknologia | Käyttötarkoitus |
|---|---|
| Python | Sovelluksen ohjelmointi |
| Flask | Verkkosovelluksen toteutus |
| SQLite | Tietokannan hallinta |
| HTML | Sivujen rakenteen luominen |
| CSS | Sivujen ulkoasun muotoilu |

## Sovelluksen asentaminen:

Vaatimukset: **Python 3.10 tai uudempi** sekä `sqlite3`-komentorivityökalu. Sovellus on kehitetty Python 3.14:llä ja testattu myös Python 3.12:lla.

1. kopioit sovelluksen koneelle

2. Hae sovellus terminaalista ja suorita:
`python3 -m venv venv`

3. aktivoi venv:
`source venv/bin/activate`

4. Asenna flask kirjasto ja tarvittava tietokanta:
`pip install flask`
ja
`sqlite3 database.db < schema.sql`

5. Aseta istuntojen allekirjoitukseen käytettävä salainen avain ympäristömuuttujaan (avainta ei tallenneta repositorioon):
`export SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")`
Jos avainta ei aseteta, sovellus arpoo uuden avaimen jokaisella käynnistyksellä ja kaikki käyttäjät kirjautuvat ulos käynnistyksen yhteydessä.

6. Suorita
`flask run`,
jonka jälkeen sovelluksen tulisi toimi osoitteessa [http://127.0.0.1:5000](http://127.0.0.1:5000)

7. lisäksi documentation kansiossa on testdata.sql, josta voi lisätä valmiin testiaineiston sovelluksen testaamista varten.
Testiaineiston saa käyttöön seuraavalla komennolla:
`sqlite3 database.db < documentation/testdata.sql`

HUOM. Kaikkien käyttäjien salasana on: testisalasana1

## Vanhan tietokannan päivitys:

Jos tietokanta on luotu ennen luokitteluja ja ilmoittautumiskommentteja, päivitä se kerran komennolla
`sqlite3 database.db < migrate.sql`.
Ota ensin varmuuskopio tiedostosta `database.db`.

## Automaattiset testit:

`python -m unittest -v`

Testit käyttävät omaa väliaikaista tietokantaansa, eivätkä ne koske tiedostoon `database.db`.
