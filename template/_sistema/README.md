# _sistema/

A casa de máquinas. Você não precisa mexer aqui.

- `brain.py`: o núcleo (o instalador copia). `python3 _sistema/brain.py --help` mostra os comandos.
- `sincronizar.py`: puxa e empurra o cérebro para o GitHub (o instalador copia e, se você quiser, agenda).
- `modelos/`: os moldes de nota. Os campos `{{assim}}` são trocados pelo `brain.py` ou pelo Claude.

O Obsidian esconde esta pasta (filtro em `.obsidian/app.json`), e o `brain.py validar` não cobra
frontmatter nem links dos moldes.
