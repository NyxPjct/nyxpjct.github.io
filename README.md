# Nyx Project R — portfólio

Site estático (HTML, CSS e JavaScript) gerado por um script Python sem dependências.
Tudo que se edita fica na pasta `site/`. O site pronto é gerado na raiz do repositório pelo GitHub Actions.

```
site/content/   ← o que você edita: perfil, áreas, projetos, competências
site/src/       ← estilo (main.css) e comportamento (main.js) do site
site/static/    ← fontes, imagens, ícone e arquivos fixos
site/tools/     ← imagens responsivas e imagens de compartilhamento (opcional)
site/build.py   ← gera o site
```

Para gerar localmente: `python3 site/build.py` (o resultado fica em `site/dist/`).
Para uma prévia com marcações de revisão: `python3 site/build.py --preview`.

## Atualizar o perfil

Edite `site/content/site.json`:

- `hero`: título, texto de apoio e botões da abertura.
- `about`: parágrafos do Sobre, em primeira pessoa (`pt` e `en`).
- `contact.channels`: canais de contato. Deixe `url` vazio para esconder um canal.
- `contact.email` e `contact.resume`: preencha para mostrar "Copiar e-mail" e o link do currículo.
- `identity.kitsune`: `true` mostra a máscara kitsune gravada na borda da lente.

Competências ficam em `site/content/skills.json`. Quando uma tecnologia aparece em
`technologies` de um projeto, ela vira um botão que mostra onde foi usada.

## Publicar um projeto

1. Copie um arquivo de `site/content/projects/` e renomeie (o nome vira o endereço: `projetos/<slug>/`).
2. Preencha os campos: `name`, `area`, `summary`, `cover`, `technologies`, `context`, `problem`,
   `contribution`, `architecture`, `features`, `decisions`, `media`, `result`, `metrics`, `learnings`, `links`.
   Campos vazios não aparecem na página.
3. Coloque a capa em `site/static/assets/projects/` e as imagens em `site/static/assets/cases/`.
4. Use `"status": "pronto"` para publicar. `"em-breve"` mostra só um aviso, e qualquer outro valor deixa o projeto de fora.
5. `"featured": true` coloca o projeto em destaque no topo da seção.
6. As versões menores das imagens e a imagem de compartilhamento são geradas sozinhas na publicação.

## Acrescentar uma área

Adicione um item em `site/content/areas.json` com `id`, `name`, `description` e `color`.
Depois aponte projetos para ela com `"area": "<id>"`. Os filtros, as contagens e a seção
Áreas se atualizam sozinhos.

## Publicação

Ao enviar qualquer mudança dentro de `site/` (pelo próprio GitHub, inclusive), o workflow
`.github/workflows/site.yml` roda o `build.py` e publica o resultado na raiz do repositório.
