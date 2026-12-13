# Pylint-raportti

Pylint antaa seuraavan raportin sovelluksesta:

```
************* Module test_app
test_app.py:1:0: C0302: Too many lines in module (1050/1000) (too-many-lines)
test_app.py:111:14: R1732: Consider using 'with' for resource-allocating operations (consider-using-with)

------------------------------------------------------------------
Your code has been rated at 9.98/10 (previous run: 9.98/10, +0.00)
```

Käydään seuraavaksi läpi raportin sisältö ja perustellaan, miksi
kyseisiä asioita ei ole korjattu sovelluksessa.

## Tiedoston avaaminen ilman with-lohkoa

Raportissa on seuraava ilmoitus:

```
test_app.py:<rivi>:14: R1732: Consider using 'with' for resource-allocating operations (consider-using-with)
```

Ilmoitus koskee testien `setUp`-metodia, jossa luodaan väliaikainen
hakemisto seuraavasti:

```python
tmp = tempfile.TemporaryDirectory()
self.addCleanup(tmp.cleanup)
```

Pylint suosittelee `with`-lohkoa, jotta resurssi suljetaan varmasti.
Tässä tapauksessa hakemiston pitää kuitenkin säilyä koko testin ajan,
eikä `with`-lohko sovi `setUp`-metodiin, koska se sulkisi hakemiston
metodin päättyessä. Siivous on hoidettu `addCleanup`-kutsulla, joka
suoritetaan jokaisen testin jälkeen myös silloin, kun testi epäonnistuu.
Siksi resurssi ei jää vuotamaan.

## Vakion nimi

*(Kirjoita tämä osio vain, jos ilmoitus näkyy lopullisessa tulosteessa.)*

```
config.py:5:0: C0103: Constant name "secret_key" doesn't conform to UPPER_CASE naming style (invalid-name)
```

<perustelu: miksi nimi on pienillä kirjaimilla, tai korjaa nimi muotoon
SECRET_KEY ja päivitä käyttö `app.secret_key = config.SECRET_KEY`>