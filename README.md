# Ludo Multiplayer

Projeto de Ludo desenvolvido em Python e React para a disciplina de Fundamentos de Sistemas Operacionais e Redes, no IFAL.

O repositório está em desenvolvimento. O servidor já aceita conexões TCP e permite criar e entrar em salas. A interface web mostra uma demonstração visual do tabuleiro; ela ainda não se comunica com o servidor. A lógica completa das partidas está sendo desenvolvida pela equipe.

## Organização

```text
projeto-redes/
├── backend/
│   ├── client/       # Cliente de terminal
│   ├── docs/         # Documentação do projeto
│   ├── models/       # Modelos e regras do jogo
│   ├── protocol/     # Mensagens trocadas pela rede
│   ├── server/       # Servidor TCP e gerenciamento de salas
│   └── tests/        # Testes do backend
├── frontend/
│   └── src/
│       ├── components/  # Partes da interface
│       ├── pages/       # Telas
│       └── styles/      # Estilos
└── README.md
```

Alguns arquivos de modelos, documentação e testes ainda estão vazios enquanto a equipe trabalha neles.

## Requisitos

- Python 3
- Node.js e npm, para executar a interface web

O backend usa apenas a biblioteca padrão do Python no momento. O arquivo `backend/requirements.txt` está vazio.

## Executar o servidor

No terminal, entre na pasta do backend:

```bash
cd backend
python -m server.server
```

O servidor escuta na porta `5000`. Para interrompê-lo, use `Ctrl+C`.

## Executar a interface web

Em outro terminal, entre na pasta do frontend:

```bash
cd frontend
npm install
npm run dev
```

Abra no navegador o endereço local mostrado pelo Vite. A tela atual é demonstrativa: o tabuleiro, os jogadores e o dado ainda não estão conectados ao servidor.

## Cliente de terminal

O cliente está em desenvolvimento. Ele pode ser iniciado a partir da pasta `backend` com:

```bash
python -m client.client
```

A comunicação entre cliente e servidor ainda está sendo integrada. As mensagens de rede usam nomes como `CREATE_ROOM` e `JOIN_ROOM`; esses nomes fazem parte do protocolo e devem permanecer iguais nos dois lados.

## Equipe

Projeto desenvolvido por cinco integrantes do curso Técnico em Desenvolvimento de Sistemas do IFAL:

- Vinícius Rodrigues da Silva
- Álefe Matheus Silva dos Santos
- Pablo Vinícius Costa Veiga
- Shayane Graziele da Silva
- João Vitor Matias Ferreira

**Disciplina:** Fundamentos de Sistemas Operacionais e Redes  
**Professor:** Dr. Leonardo Medeiros  
**Instituição:** Instituto Federal de Alagoas (IFAL) — Campus Maceió