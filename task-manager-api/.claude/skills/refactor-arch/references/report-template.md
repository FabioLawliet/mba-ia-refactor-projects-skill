# Template do relatório de auditoria (Fase 2)

## Regras de preenchimento

- O relatório começa com o resumo da Fase 1, no formato definido no `SKILL.md`.
- Ordem: CRITICAL → HIGH → MEDIUM → LOW. Dentro do mesmo nível, maior impacto primeiro.
- `File` usa caminho relativo à raiz do projeto com linhas exatas: `app.py:7`, `models.py:28,47-50`. Vários arquivos: separe com `;`.
- Um achado por problema, não por ocorrência.
- `Description` diz o que o código faz, com o trecho ou nome envolvido. `Impact` diz a consequência concreta. `Recommendation` diz a ação, citando o destino no MVC.
- As contagens do Summary e o total precisam bater com a lista.
- A seção de APIs deprecated é obrigatória, mesmo que seja para dizer que nada foi encontrado e como foi verificado.
- Escreva no idioma do usuário; mantenha os títulos e rótulos do template.

## Template

```markdown
<resumo da Fase 1>

================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome da pasta>
Stack:   <linguagem + framework + banco>
Files:   <N> analyzed | ~<L> lines of code
Date:    <AAAA-MM-DD>

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <Nome do anti-pattern> (AP-XX)
File: <arquivo>:<linhas>
Description: <o que foi encontrado>
Impact: <consequência concreta>
Recommendation: <correção> (T-XX)

### [HIGH] ...

## Deprecated APIs
| File | API | Status | Replacement |
|------|-----|--------|-------------|
| <arquivo:linhas> | <api> | <deprecated/legacy desde qual versão> | <substituto> |

Verification: <como foi verificado, incluindo a auditoria de dependências>

## Proposed Changes
Target structure: <árvore resumida>

Contract changes: <respostas que vão mudar e por quê, ou "none">

Not applied automatically: <achados que dependem de decisão do usuário, ou "none">

================================
Total: <N> findings
================================
```

Depois do relatório, imprima fora do arquivo:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```
