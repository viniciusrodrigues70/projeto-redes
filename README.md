# Ludo Multiplayer

Jogo de Ludo para 2 a 4 pessoas. O servidor em Python controla as salas e as regras; a interface em React se conecta a ele pela rede.

## Requisitos

- Python 3.10 ou mais recente
- Node.js e npm

O servidor usa somente bibliotecas que já vêm com o Python.

## Iniciar o servidor

Em um terminal, na pasta do projeto:

```bash
cd backend
python -m server.server
```

O servidor escuta na porta `5000` e aceita conexões do cliente de terminal e da interface web.

## Iniciar a interface web

Em outro terminal, na pasta do projeto:

```bash
cd frontend
npm install
npm run dev
```

Abra o endereço local mostrado pelo Vite. Para jogar em mais de um computador na mesma rede, abra esse endereço pelo computador do servidor usando o IP da máquina que está executando o Vite. O Vite fica disponível na rede local e a interface usa o mesmo nome de host na porta `5000` para chegar ao servidor.

Se o servidor estiver em outro computador, configure `VITE_SERVER_HOST` antes de iniciar o Vite. Se ele usar outra porta, configure também `VITE_SERVER_PORT`.

## Jogar

1. Digite seu nome e crie uma sala ou informe o código de uma sala existente.
2. Compartilhe o código da sala com os outros jogadores.
3. Com pelo menos dois jogadores, o anfitrião inicia a partida.
4. Na sua vez, lance o dado e clique em uma peça destacada para movê-la.

As peças saem da base com 6, capturas devolvem peças adversárias à base, e é preciso tirar o valor exato para chegar ao centro. Tirar 6, capturar uma peça ou levar uma peça ao centro concede turno extra. Três resultados 6 seguidos encerram o turno.

## Cliente de terminal

O cliente de terminal também pode entrar nas salas e jogar. Inicie o servidor e, em outro terminal, execute:

```bash
cd backend
python -m client.client
```

Comandos: `criar`, `entrar CODIGO`, `iniciar`, `rolar`, `mover NUMERO` (use 0 a 3) e `sair`.

## Testes do servidor

Na pasta `backend`, execute:

```bash
python -m unittest discover -s tests
```

Os testes usam apenas `unittest`, que faz parte do Python.