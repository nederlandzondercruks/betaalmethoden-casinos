# Betaalmethoden die Nederlandse online casino's zelf noemen

Uitgegeven door [onlinecasinozondercruks.io](https://onlinecasinozondercruks.io/betaalmethoden-online-casino/), waar de lijst per casino als gewone pagina staat.

Welke betaalmethode een casino aanbiedt, vind je meestal pas na het aanmaken van een account. Deze repository bewaart wat het casino
zelf zonder inloggen op zijn openingspagina laat zien: een logo van iDEAL in de voettekst, een zin als “storten met iDEAL of
creditcard”. Per regel staat het casino, de methode, de pagina waar we het lazen en een kort fragment.

Het is dus geen volledige lijst van wat een casino accepteert. Een methode die niet op de openingspagina staat, kan er toch
zijn, en een logo kan blijven staan terwijl de methode weg is. Wil je zeker zijn, kijk dan bij het casino zelf.

## Bestanden in deze repository

| Pad | Wat het bevat |
|---|---|
| `data/betaalmethoden.json` | Eén regel per casino en methode. |
| `data/betaalmethoden.csv` | Dezelfde regels als CSV (UTF-8, komma). |
| `data/casinos.json` | Welke casino's we probeerden te lezen, welke pagina's, en wat de uitkomst was (ook waarom een casino ontbreekt). |
| `data/wijzigingen.json` | Het verschil met de vorige lezing: welke methoden erbij of weg zijn. |
| `scripts/bijwerken.py` | Haalt de casinopagina's op en maakt daarmee de bestanden hierboven. |

De kolommen van een regel:

| Kolom | Toelichting |
|---|---|
| `casino`, `domein` | Naam van het casino en zijn Nederlandse domein. |
| `methode` | Naam van de betaalmethode, in één vaste schrijfwijze (bijvoorbeeld `iDEAL`, `Mastercard`). |
| `bewijs` | `logo` als de naam in de alt-tekst, titel of bestandsnaam van een plaatje staat; `tekst` als hij in de zichtbare tekst staat. |
| `fragment` | De alt-tekst of bestandsnaam, of hoogstens twaalf woorden uit de tekst rond de naam. |
| `bron_url` | De pagina van het casino waar het fragment staat. |
| `gelezen_op` | De dag waarop we die pagina lazen. |

## Welke casino's, en welke niet

De lijst volgt de casino's met een Nederlandse vergunning die we ook voor onze bonuspagina lezen. Per casino zie je in
`data/casinos.json` een status: `gelezen`, `gelezen, geen methode genoemd` of `niet gelezen`, met de reden. Redenen zijn
onder meer: de pagina geeft zonder JavaScript geen tekst (de pagina is dan te leeg om iets uit te halen), de site antwoordt
met HTTP 403, of `robots.txt` noemt een AI-agent bij naam. Zo'n site lezen we niet, en andere sites ook niet als
`robots.txt` ons de pagina verbiedt.

## Bijwerken

```
python -I scripts/bijwerken.py --dry-run     # toon wat er verandert, schrijf niets
python -I scripts/bijwerken.py --schrijf     # lees alle casino's en schrijf de bestanden
python -I scripts/bijwerken.py --csv         # de CSV opnieuw opbouwen uit de JSON
```

Het programma haalt per casino de pagina's uit `data/casinos.json` op, laat scripts, stijlen en JSON buiten beschouwing en zoekt
de bekende namen van betaalmethoden. Cryptomunten en een paar banknamen tellen alleen als logo, omdat ze in gewone tekst te
vaak iets anders betekenen. Het schrijft elke keer een nieuw `data/wijzigingen.json`, zodat je ziet wat er is veranderd
voordat je het overneemt. We lezen eens per maand.

Alleen de standaardbibliotheek van Python 3. Hoogstens één verzoek per seconde, een eigen User-Agent, `robots.txt` gevolgd. Staat
`ALL_PROXY` op een `socks5h://`-adres, dan loopt het verkeer via `curl`. Tests: `python -m unittest discover -s tests`.

## Waar de gegevens vandaan komen

- De regels komen van de openbare pagina's van de casino's zelf; de link naar die pagina staat bij elke regel. We nemen de
  pagina's niet over, alleen een naam en een kort fragment.
- De data en de tekst staan onder [CC BY 4.0 Naamsvermelding](https://creativecommons.org/licenses/by/4.0/); het script
  staat onder de [MIT-licentie](LICENSE).
- Noem bij hergebruik “onlinecasinozondercruks.io”.

Fouten of een casino dat ontbreekt: meld het via een issue. In deze repository staan geen aanbevelingen, aanbiedingen of
affiliatelinks, alleen feiten.
