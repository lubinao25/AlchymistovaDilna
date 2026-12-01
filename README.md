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
- **C** – vyčistit mřížku, **R** – začít úkol znovu (po dohrání celou hru).
- Hra má 4 úkoly; meziprodukty (Tonikum, Popel, ...) se vrací do zásob a lze je použít v dalších receptech.

## Testy

```powershell
python -m pytest
```
