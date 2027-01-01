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

## Como funciona

O Claude Code roda cada trava **antes** de o Claude usar uma ferramenta. A trava lê o que vai acontecer e responde:

- nada: a ação segue;
- **pede ordem:** aparece uma janela para você permitir ou recusar;
- **barra:** a ação é bloqueada e o Claude recebe o motivo.

## Cada trava e como destravar

### Chaves

Confere o que está sendo escrito ou rodado, o que entra no `git commit` e o que o `git push` enviaria. Conhece chaves privadas e os formatos AWS, GitHub, Anthropic, OpenAI, Google, Slack e Stripe de produção. Valores marcados como exemplo ou falso passam. **Barra.**

**Para destravar:** não há liberação. Tire a chave do texto.

### Publicação

**Barra** o `git push`. **Pede ordem** antes de `gh pr create` ou `merge`, `gh release`, `gh repo`, `gh gist create`, gravação com `gh api`, `npm publish`, `twine upload` e `wrangler deploy`.

**Para destravar o `git push`**, por 15 minutos, rode você mesmo no PowerShell:

```
Set-Content "$HOME\.claude\hublocks-hooks\liberar-envio" ok
```

Nos outros comandos, clique em permitir na janela.

### E-mail

**Pede ordem** antes de uma ferramenta de e-mail ou mensagem, ou de um comando que envia e-mail. Rascunhos e mensagens entre conversas do Claude passam.

**Para destravar:** clique em permitir na janela.

### Travamento

Confere arquivos `.ps1`, `.bat`, `.cmd` e `.py` quando o Claude os escreve. **Barra** o script que reabre a si mesmo sem trava, ou que procura o grupo `Administrators` pelo nome. **Pede ordem** em laço sem pausa e sem saída.

**Para destravar:** corrija o script (por exemplo, passe `-Elevated` e não reabra quando ele estiver lá). Quando pedir ordem, clique em permitir.

### Pasta

**Pede ordem** antes de um comando que muda o ramo ou os arquivos (`switch`, `checkout`, `reset`, `stash`, `rebase`, `merge`, `pull`, `restore`, `clean`) em uma pasta onde outra conversa escreveu nos últimos 30 minutos.

**Para destravar:** clique em permitir, espere 30 minutos, ou use uma cópia separada com `git worktree add`.

### Coautoria (opcional)

**Barra** commit ou junção de pedido sem esta linha, depois de uma linha em branco: `Co-authored-by: Claude <noreply@anthropic.com>`

**Para destravar**, por 15 minutos, rode você mesmo no PowerShell:

```
Set-Content "$HOME\.claude\hublocks-hooks\liberar-sem-coautoria" ok
```

## Regras da liberação

Só você libera: o Claude é barrado se tentar gravar um arquivo de liberação. Os 15 minutos contam da última vez que você gravou.

Para desligar **todas** as travas, rode você mesmo:

```
python C:\hubLOCKS\tools\install_hooks.py --remove
```

## Limites

Pegam só os casos conhecidos. Um pedido de ordem pode passar sem janela no modo automático, e nenhuma trava enxerga um clique no navegador.

## Testar

```
python -m unittest discover -s tests
```
