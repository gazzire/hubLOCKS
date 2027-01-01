# hubLOCKS

[English](README.md)

Travas de segurança para o Claude Code. De graça, só precisa de Python, roda no seu computador.

## Travas

| Trava | O que faz |
|---|---|
| Chaves | Não deixa gravar nem publicar senha ou chave nos formatos que conhece |
| Publicação | Barra o `git push` até você liberar; pede ordem antes de outras publicações |
| E-mail | Pede ordem antes de enviar e-mail ou mensagem por ferramenta ou comando |
| Travamento | Barra scripts que podem travar o computador ao abrir |
| Pasta | Avisa quando duas conversas mexem na mesma pasta |
| Coautoria (opcional) | Exige a linha de coautoria do Claude nos commits e junções |

## Instalar

```
git clone https://github.com/gazzire/hubLOCKS C:\hubLOCKS
```

```
python C:\hubLOCKS\tools\install_hooks.py
```

Use `--coauthor` para a trava opcional e `--remove` para desligar. As travas são copiadas para `~/.claude/hublocks-hooks`; rode o instalador de novo depois de atualizar.

Se você já usa as travas do [HUBPro](https://github.com/gazzire/HUBPro), remova aquelas antes (`python tools/install_hooks.py --remove` no HUBPro), senão cada conferência roda duas vezes.

## Liberar

Só você libera, no seu terminal. Publicação, por 15 minutos:

```
Set-Content "$HOME\.claude\hublocks-hooks\liberar-envio" ok
```

Commit sem a linha de coautoria, por 15 minutos:

```
Set-Content "$HOME\.claude\hublocks-hooks\liberar-sem-coautoria" ok
```

## Limites

Pegam só os casos conhecidos. Um pedido de ordem pode passar sem janela no modo automático, e nenhuma trava enxerga um clique no navegador.

## Testar

```
python -m unittest discover -s tests
```
