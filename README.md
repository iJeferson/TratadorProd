# Tratador de Produtividade

Aplicação desktop para Windows que **lê exportações CSV** de atendimentos, **normaliza e enriquece** os dados, gera uma **planilha Excel tratada** e oferece um **dashboard interativo** no navegador (Plotly Dash).

---

## Índice

- [Visão geral](#visão-geral)
- [Galeria de telas](#galeria-de-telas)
- [Requisitos](#requisitos)
- [Instalação e execução](#instalação-e-execução)
- [Gerar executável (.exe)](#gerar-executável-exe)
- [Fluxo de uso](#fluxo-de-uso)
- [Funcionalidades](#funcionalidades)
- [Colunas e tratamentos](#colunas-e-tratamentos)
- [Dashboard](#dashboard)
- [Arquitetura do projeto](#arquitetura-do-projeto)
- [Configuração](#configuração)
- [Solução de problemas](#solução-de-problemas)
- [Como adicionar mais prints](#como-adicionar-mais-prints)

---

## Visão geral

| Item | Descrição |
|------|-----------|
| **Interface principal** | Janela Tkinter (desktop) |
| **Entrada** | Arquivo `.csv` (exportações brasileiras; vários encodings/separadores) |
| **Saída** | `NOME_ARQUIVO_TRATADO.xlsx` na mesma pasta do CSV |
| **Dashboard** | `http://127.0.0.1:8050` (abre no navegador após processar) |
| **Empacotamento** | PyInstaller → `dist/TratadorProd.exe` |

```mermaid
flowchart LR
    A[CSV de entrada] --> B[Leitura robusta]
    B --> C[Pipeline de tratamento]
    C --> D[Excel _TRATADO.xlsx]
    C --> E[Repositório em memória]
    E --> F[Dashboard Dash]
```

---

## Galeria de telas

Capturas disponíveis em [`docs/images/`](docs/images/).

### Tela principal

![Tela principal — aguardando CSV](docs/images/01-tela-principal.png)

*Janela inicial: botões para processar CSV e abrir o dashboard.*

### Processamento em andamento

![Processando arquivo](docs/images/02-processando.png)

*Status laranja enquanto o CSV é lido, tratado e exportado.*

### Conclusão

![Sucesso ao gerar Excel](docs/images/03-sucesso.png)

*Mensagem de sucesso com caminho do arquivo `_TRATADO.xlsx`.*

### Dashboard

![Dashboard — visão geral](docs/images/04-dashboard-visao-geral.png)

*Indicadores, filtros (posto, operador, datas/horas) e gráficos interativos no navegador.*

---

## Requisitos

- **Sistema operacional:** Windows 10/11 (o som de conclusão usa `winsound`)
- **Python:** 3.10 ou superior (recomendado 3.12)
- **Navegador:** qualquer navegador moderno para o dashboard
- **Dependências:** ver [`requirements.txt`](requirements.txt)

| Pacote | Uso |
|--------|-----|
| `pandas` | Leitura CSV e transformações |
| `openpyxl` | Exportação Excel |
| `plotly` | Gráficos |
| `dash` | Dashboard web embutido |

Para gerar o `.exe` localmente: **PyInstaller** (instalado pelo script `build.ps1`).

---

## Instalação e execução

### 1. Clonar ou copiar o projeto

```powershell
cd C:\caminho\para\TratadorProd
```

### 2. Instalar dependências

```powershell
python -m pip install -r requirements.txt
```

### 3. Executar

Qualquer uma das opções:

```powershell
python main.py
```

```powershell
python -m tratador_prod
```

```powershell
python teste.py
```

*(O `teste.py` existe apenas por compatibilidade com o script legado.)*

### 4. Ícone da janela (opcional)

Coloque `icone.ico` na **raiz do projeto**. O aplicativo e o build do exe usam esse arquivo quando presente.

---

## Gerar executável (.exe)

### Script automático (recomendado)

```powershell
.\build.ps1
```

Saída: **`dist\TratadorProd.exe`** (arquivo único, sem console, ~50 MB).

### Spec manual

```powershell
pip install pyinstaller
pyinstaller TratadorProd.spec
```

### O que o build inclui

- Pacote `tratador_prod` completo
- Módulos ocultos do Dash, Plotly, Flask e openpyxl
- `icone.ico` na raiz (se existir), embutido no bundle

---

## Fluxo de uso

1. Abra o **Tratador de Produtividade** (`main.py` ou `TratadorProd.exe`).
2. Clique em **Selecionar CSV e processar** e escolha o arquivo.
3. Aguarde o status **Concluído** e o aviso sonoro.
4. Abra o Excel `*_TRATADO.xlsx` gerado na mesma pasta do CSV original.
5. Clique em **Abrir dashboard no navegador** para analisar KPIs e gráficos com filtros.

> O dashboard só carrega dados **depois** de processar pelo menos um CSV na sessão atual.

---

## Funcionalidades

### Leitura de CSV

- Tentativa automática de **encoding**: UTF-8, UTF-8 com BOM, Latin-1, CP1252
- Tentativa de **separador**: vírgula, ponto-e-vírgula, tabulação
- Normalização de nomes de colunas (trim e aliases configuráveis)
- Linhas inválidas ignoradas (`on_bad_lines="skip"`)

### Tratamento de dados (pipeline)

Cada etapa é uma classe independente (fácil de estender):

| Etapa | O que faz |
|-------|-----------|
| Normalização de colunas | Aliases (`DATA_NASCIME` → `DATA_NASCIMENTO`, etc.) |
| Coluna OPERADOR | Detecta `COLABORADOR`, `USUARIO`, `MATRICULA`, etc. |
| Colunas texto | Trim; remove `nan`/`None` literais |
| PROTOCOLO / CPF | Protocolo como texto; CPF sem `.0` de float |
| Datas | `DATA_NASCIMENTO`, `DT_ATENDIMENTO`, `FIM_ATENDIMENTO` |
| Tempo de atendimento | `TEMPO_HORAS` (HH:MM:SS) e `TEMPO_ATENDIMENTO_MIN` |
| Carteira impressa | Padronização para maiúsculas |
| ERRO_RFB | Só mantém mensagens reais (ignora 0, placeholders, "ok") |
| Idade | `IDADE_ATENDIMENTO` calculada no dia do atendimento |

### Exportação Excel

- Aba **Dados** com auto-filtro
- `PROTOCOLO` e `CPF` com formato texto (`@`)
- Largura de colunas automática (máx. 45; `ERRO_RFB` fixo em 20)
- Datas de nascimento como `AAAA-MM-DD` na exportação

### Dashboard

- **KPIs:** protocolos, postos, operadores, carteiras impressas, dias com atendimento, média/dia
- **Filtros:** posto, operador (dependente do posto), data/hora inicial e final
- **Gráficos:** barras por posto/operador, pizza carteira, barras por hora, linha por dia, histograma de idade
- Interface **responsiva** (mobile/desktop)
- Calendário com meses em **português** (script injetado no Dash)

---

## Colunas e tratamentos

### Aliases automáticos de coluna

Definidos em [`tratador_prod/config.py`](tratador_prod/config.py):

| Nome no CSV | Normalizado para |
|-------------|------------------|
| `DATA_NASCIME` | `DATA_NASCIMENTO` |
| `DATA_NASCIMEN` | `DATA_NASCIMENTO` |
| `NOME_CIDADAO` | `NOME_CIDADAO` |

### Detecção de OPERADOR

Se não existir coluna `OPERADOR`, o sistema procura, entre outras:

`COLABORADOR`, `NOME_COLABORADOR`, `USUARIO`, `LOGIN`, `MATRICULA`, `USR_ATENDIMENTO`, ou qualquer coluna cujo nome contenha `COLABOR`.

### Detecção de carteira impressa

Prioridade: `CARTEIRA_IMPRES`, `CARTEIRA_IMPRE`, `CARTEIRA_IMPRESS`, `CARTEIRA_IMP`, ou coluna com `CARTEIRA` + `IMP` no nome.

Valores normalizados para gráficos: **SIM** / **NAO** (aceita S, N, 1, 0, YES, TRUE, etc.).

### Colunas derivadas úteis

| Coluna | Descrição |
|--------|-----------|
| `DATA_NASCIMENTO_STR` | Data formatada (uso interno; removida no Excel) |
| `TEMPO_HORAS` | Duração entre início e fim do atendimento |
| `TEMPO_ATENDIMENTO_MIN` | Mesma duração em minutos (inteiro) |
| `IDADE_ATENDIMENTO` | Idade em anos no dia do atendimento (0–120) |

---

## Dashboard

| Configuração | Valor padrão |
|--------------|--------------|
| URL | `http://127.0.0.1:8050/` |
| Porta | `8050` (`PORTA_DASH` em `config.py`) |
| Servidor | Thread em background (daemon); não bloqueia a janela Tk |

### Filtros de data/hora

- Sem hora: intervalo por **dia calendário** (data final inclusiva até 23:59:59 do dia)
- Com hora (`type=time`): recorte preciso com `dataThora`

### Chave de operador

Evita duplicar o mesmo colaborador por diferença de tipo (`123`, `123.0`, `"123"`). Implementação em [`tratador_prod/domain/collaborator.py`](tratador_prod/domain/collaborator.py).

---

## Arquitetura do projeto

```
TratadorProd/
├── main.py                 # Entrada principal / PyInstaller
├── teste.py                # Compatibilidade legado
├── requirements.txt
├── build.ps1               # Build do .exe
├── TratadorProd.spec
├── README.md
├── docs/
│   └── images/             # ← Coloque seus prints aqui
├── dist/
│   └── TratadorProd.exe
└── tratador_prod/
    ├── bootstrap.py        # Composition Root (injeção de dependências)
    ├── config.py
    ├── paths.py
    ├── domain/             # Regras de negócio puras
    ├── io/                 # CSV e Excel
    ├── processing/         # Pipeline + transformadores
    ├── data/               # Repositório em memória
    ├── services/           # Casos de uso
    ├── dashboard/          # Factory Dash + gráficos
    └── ui/                 # Interface Tkinter
```

### Princípios e padrões

| Padrão / princípio | Onde |
|--------------------|------|
| **SRP** | Um transformador por tipo de dado |
| **OCP** | Novos transformadores no pipeline sem alterar os existentes |
| **DIP** | Serviços dependem de `Protocol` (leitor, exportador, repositório) |
| **Strategy** | `CsvRobustReader` |
| **Chain of Responsibility** | `DEFAULT_TRANSFORMERS` |
| **Repository** | `InMemoryDashboardRepository` |
| **Factory** | `DashAppFactory` |
| **Builder** | `DashboardChartsBuilder` |
| **Facade** | `CsvProcessingService` |

---

## Configuração

Edite [`tratador_prod/config.py`](tratador_prod/config.py):

```python
NOME_SISTEMA = "Tratador de Produtividade"
PORTA_DASH = 8050
RENOMEAR_COLUNAS = { ... }
```

Para novos aliases de coluna, adicione entradas em `RENOMEAR_COLUNAS`.

Para alterar transformações, crie uma classe em [`tratador_prod/processing/transformers.py`](tratador_prod/processing/transformers.py) e registre em `DEFAULT_TRANSFORMERS`.

---

## Solução de problemas

| Problema | Possível causa | O que fazer |
|----------|----------------|-------------|
| Dashboard não abre | CSV ainda não processado | Processe um CSV antes |
| Erro ao abrir dashboard | Dash/Plotly não instalados | `pip install plotly dash` |
| CSV com uma coluna só | Separador errado | Confirme `;` ou `,` no arquivo; o leitor tenta vários |
| Porta 8050 em uso | Outro app ou sessão anterior | Feche o processo na porta ou mude `PORTA_DASH` |
| exe grande (~50 MB) | Dash + Plotly embutidos | Normal para `--onefile` |
| Ícone não aparece | Falta `icone.ico` na raiz | Copie o `.ico` e rode `build.ps1` de novo |

---

## Como adicionar mais prints

O README lista **somente** os arquivos que existem em `docs/images/`. Para incluir uma nova tela:

1. Salve o PNG em `docs/images/` (ex.: `05-dashboard-filtros.png`).
2. Adicione um bloco na seção [Galeria de telas](#galeria-de-telas), por exemplo:

```markdown
### Filtros do dashboard

![Filtros](docs/images/05-dashboard-filtros.png)

*Legenda da tela.*
```

3. Atualize a lista em [`docs/images/README.md`](docs/images/README.md) se quiser manter o inventário da pasta.

**Privacidade:** em documentação compartilhada, anonimize CPF, nomes e protocolos nos prints.

---

## Licença e uso

Projeto de uso interno/operacional. Ajuste licença e créditos conforme a política da sua organização.

---

*Documentação gerada para a estrutura modular `tratador_prod`. Última revisão alinhada ao build PyInstaller e dashboard na porta 8050.*
