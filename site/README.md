# Nyx Project R — portfólio

Site estático (HTML, CSS e JavaScript) gerado por um script Python sem dependências.
O conteúdo fica em `content/` (JSON) e o site pronto é gerado na raiz pelo GitHub Actions.

```
content/   ← o que você edita: perfil, áreas, projetos, competências
src/       ← estilo (main.css) e comportamento (main.js) do site
static/    ← fontes, imagens, ícone e arquivos fixos
tools/     ← imagens responsivas e imagens de compartilhamento (opcional)
build.py   ← gera o site
```

Para gerar localmente: `python3 build.py` (o resultado fica em `dist/`).
Para uma prévia com marcações de revisão: `python3 build.py --preview`.

## Atualizar o perfil

Edite `content/site.json`:

- `hero`: título, texto de apoio e botões da abertura.
- `about`: parágrafos do Sobre, em primeira pessoa (`pt` e `en`).
- `contact.channels`: canais de contato. Deixe `url` vazio para esconder um canal.
- `contact.email` e `contact.resume`: preencha para mostrar "Copiar e-mail" e o link do currículo.
- `identity.kitsune`: `true` mostra a máscara kitsune gravada na borda da lente.

Competências ficam em `content/skills.json`. Quando uma tecnologia aparece em
`technologies` de um projeto, ela vira um botão que mostra onde foi usada.

## Publicar um projeto

1. Copie um arquivo de `content/projects/` e renomeie (o nome vira o endereço: `projetos/<slug>/`).
2. Preencha os campos: `name`, `area`, `summary`, `cover`, `technologies`, `context`, `problem`,
   `contribution`, `architecture`, `features`, `decisions`, `media`, `result`, `metrics`, `learnings`, `links`.
   Campos vazios não aparecem na página.
3. Coloque a capa em `static/assets/projects/` e as imagens em `static/assets/cases/`.
4. Use `"status": "pronto"` para publicar. `"em-breve"` mostra só um aviso, e qualquer outro valor deixa o projeto de fora.
5. `"featured": true` coloca o projeto em destaque no topo da seção.
6. Opcional: `python3 tools/images.py` (versões menores das imagens) e `python3 tools/og.py` (imagem de compartilhamento).

## Acrescentar uma área

Adicione um item em `content/areas.json` com `id`, `name`, `description` e `color`.
Depois aponte projetos para ela com `"area": "<id>"`. Os filtros, as contagens e a seção
Áreas se atualizam sozinhos.

## Publicação

Ao enviar mudanças em `content/`, `src/`, `static/` ou `build.py`, o workflow
`.github/workflows/site.yml` roda o `build.py` e publica o resultado na raiz do repositório.
