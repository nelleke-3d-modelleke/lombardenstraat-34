# Lombardenstraat 34 – FreeCAD-model

<a href="https://nelleke-3d-modelleke.github.io/lombardenstraat-34/"><img src="https://raw.githubusercontent.com/nelleke-3d-modelleke/.github/main/profile/beeld/logo.png" align="right" width="130" alt="Nelleke 3D Modelleke"></a>

**[Vlieg rond dit model in je browser](https://nelleke-3d-modelleke.github.io/lombardenstraat-34/)**

![lombardenstraat-34](renders/geheel.png)

Hoekpand op de hoek van de Lombardenstraat en het Zuivelplein in Bergen op Zoom, vroeger Parade 6. Aannemer Antonie Vriens kreeg op 14 februari 1924 vergunning om het oude huis Zuivelplein 7 af te breken en hier een "heerenhuis" te bouwen. Volgens het West-Brabants Archief was het de ambtswoning van de directeur van het postkantoor; later zat er een woningbureau in en nu is het een winkel. Het bouwdossier noemt geen architect, maar Vriens ondertekende de tekening zelf en een provinciale inventarisatie uit 1993 noemt hem als architect. De stijl past het best bij late overgangsarchitectuur; dat is onze eigen indeling. Baksteen met banden van siertegels, een afgeschuinde hoek met topgevel, een erker en twee balkons.

Het model toont de buitenkant in twee standen: **nu** (met de winkelingang die pas sinds kort op de hoek zit, zonder reclame) en **rond 1975**. Het interieur zit er niet in. In FreeCAD zet je de groep `B Nu` uit en `C Rond 1975` aan.

- `model/Lombardenstraat_34.FCStd` – mm, x = oost, y = noord, z = 0 = NAP +7.34 m, oorsprong = hart van de BAG-omtrek.
- `scripts/`: `bouw.sh`, `inkleuren.py`, `renders.sh`. In de grijze omgeving staan de Peperbus en de Sint-Gertrudiskerk als vereenvoudigde versie van ons [eigen model](https://github.com/nelleke-3d-modelleke/peperbus) (`kerk_grijs.py`).

## Bronnen
Het bouwdossier uit 1924 (aanvraag, beschrijving, tekening en vergunning) en vier foto's uit 1974 tot 1976 van Dick de Boer, Louis Weijs en Ben Steffen, allemaal in het West-Brabants Archief, twee foto's van rond 2025, vier recente detailfoto's, zeven eigen foto's uit december 2026, laserhoogte, luchtfoto's en gebouwenregister. Voor architect en stijl: de cultuurhistorische inventarisatie van Bergen op Zoom (1993) en een stijlbeschrijving van de gemeente Den Haag (2017). De tekening en de foto's van anderen zijn alleen geraadpleegd; alle foto's blijven buiten deze repo. De volledige lijst met makers, licenties en ophaaldatum staat in [`referentie/RECHTEN.md`](referentie/RECHTEN.md).

## Maten
- Gevels, erker, balkons en topgevel: twee foto's van rond 2025 en een van 1974 samen teruggerekend, met de laserhoogte als schaal. Ongeveer 5 tot 10 cm.
- Omtrek: gebouwenregister (BAG). Nok en dakhelling: laserhoogte (AHN) en de foto's; die verschillen onderling ongeveer 20 cm, het model zit ertussenin. Dakkapellen, dakramen en schoorsteen: teruggerekend van de foto's.
- Hoekbalkon: vijfzijdige vorm uit de bouwtekening van 1924, maten passend gemaakt op twee foto's.
- Hoekingang, consoles, plint, portiek met ronde hoekstenen en kleur van de baksteen: naar de detailfoto's, maten geschat.
- Hoeken van de topgevel: penant met ronde staven en een waaier van zeven steenlagen, naar een eigen foto en twee foto's vanaf het plein; maten geschat.
- Dakkapellen, vierkante regenpijpen en het houtsnijwerk van de loggia (motief in de balken, schoren, klossen): naar de eigen foto's, maten geschat.
- Loggia, tegelpatronen, goot, lantaarn en kleur van de baksteen: naar de eigen foto's, maten geschat.
- Deuren aan het dakterras: bouwtekening uit 1924, op hoofdlijnen bevestigd door een eigen foto. Rolluiken, stalen terrashek en de openingen onder het terras komen van die foto, maten geschat.

## Aangenomen
- Het onderste deel van de pui in de loggia, dat achter het balkonhek schuilgaat.
- Het terrashek rond 1975: volgens de bouwtekening. Het onderste deel van de zijopeningen onder het terras, dat achter een poort zit. Die poort zelf staat niet in het model, net als het groene net dat nu om de balkons hangt.
- De achtergevel volgt de bouwtekening. Of hij precies zo is gebouwd, is niet te controleren. Op andere plekken week de bouw af: de erker was getekend als balkon.
- De lage achterbouw en het deel van de zijkant dat vanaf de straat niet te zien is.
- De indeling van de deur in het portiek aan de Lombardenstraat en het onderste deel van de hoekdeur, dat op de foto's niet te zien is.
- De plaats van het rechter raam op de begane grond, dat na 1975 is toegevoegd.
- Kleuren rond 1975: de foto's zijn zwart-wit. De dakpannen hebben in beide standen dezelfde kleur.
- Het patroon van tegels en glas-in-lood is vereenvoudigd. De kleuren van het glas komen van één raam, van binnenuit gefotografeerd.

## Licentie
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.nl): vrij te gebruiken en aan te passen met naamsvermelding (*nelleke-3d-modelleke*), niet commercieel. Gemaakt met hulp van Claude.

Uitgezonderd zijn gegevens van anderen, die hun eigen voorwaarden houden: hoogtekaart AHN en BAG (open data), luchtfoto's van Beeldmateriaal.nl via PDOK (CC BY 4.0, uitsnede) en buurpanden 3DBAG (CC BY 4.0, 3D geoinformation / 3DGI). Foto's van anderen zijn niet opgenomen.

## Bijwerken
Het FreeCAD-bestand in `model/` is de bron. Na een push leest GitHub het opnieuw in en werkt het de [pagina op de site](https://nelleke-3d-modelleke.github.io/lombardenstraat-34/) bij. De beelden in `renders/` maak je zelf opnieuw met de [tooling](https://github.com/nelleke-3d-modelleke/tooling). Let op: `bouw` maakt het model opnieuw uit de scripts en overschrijft wijzigingen die met de hand in FreeCAD zijn gedaan.
