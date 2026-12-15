# Alchymistova Dílna
Jednoduchá logická puzzle hra která se nazývá Alchymistova dílna, ve které hráč skládá suroviny na mřížce a vyrábí zadané předměty podle receptů.

## Spuštění (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m alchemist_workshop
```

Na Linuxu/macOS aktivujte prostředí pomocí `source .venv/bin/activate`.
Používá se `pygame-ce` (udržovaný nástupce pygame, má balíčky i pro nové verze Pythonu).

## Ovládání

- Klikni na surovinu v zásobách a pak na prázdné políčko mřížky 5×5.
- Klik na obsazené políčko surovinu vrátí do zásob.
- **Enter** – vyrobit: suroviny receptu musí ležet v řadě (vodorovně nebo svisle), na pořadí nezáleží.
- **C** – vyčistit mřížku, **R** – začít úkol znovu, **N** – nová hra, **H** – nápověda.
- Hra má 7 příběhových úkolů. Meziprodukty (Tonikum, Popel, Dým, ...) se vrací do zásob a lze je použít v dalších receptech.
- Zbylé suroviny se přenášejí do dalšího úkolu, nic se neztrácí.
- Každé položení, odebrání i výroba stojí **tah**. Tahů je omezený počet; když dojdou, úkol se nepovede (R = zkusit znovu).
- Hvězdičky (1–3) dostaneš podle počtu tahů: méně tahů = víc hvězd. Hvězdy dávají body do skóre.
- Šedé **překážky** na mřížce nejdou použít.
- **Jiskra** je katalyzátor: nahradí libovolnou surovinu v receptu (když existuje přesná kombinace, hra ji preferuje).
- Zelené zvýraznění na mřížce ukazuje, že na ní už leží recept k vyrobení.
- Po dokončení příběhu pokračuje **Nekonečná zkouška** s náhodnými úkoly.

## Testy

```powershell
python -m pytest
```

## Sestavení .exe (Windows)

Spustíš-li `build_exe.bat`, vznikne `dist\AlchymistovaDilna.exe` a `dist\AlchymistovaDilna-windows.zip`.

Release na GitHubu se vytvoří automaticky: pushni tag `vX.Y.Z` a workflow `.github/workflows/build-windows.yml` spustí testy, sestaví `.exe` a `.zip` a připojí je k release.

```powershell
git tag v1.1.0
git push origin v1.1.0
```
