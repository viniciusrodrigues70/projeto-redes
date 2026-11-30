# Backend do Ludo Multiplayer

O backend contém o servidor TCP, o cliente de terminal, o protocolo de mensagens, os modelos do jogo e os testes. Algumas dessas partes ainda estão sendo implementadas pela equipe.

Consulte o [README principal](../README.md) para ver a estrutura completa e as instruções para executar o projeto.

## Executar o servidor

A partir desta pasta (`backend`):

```bash
python -m server.server
```

O servidor usa a biblioteca padrão do Python e escuta na porta `5000`.

## Executar o cliente de terminal

A partir desta pasta:

```bash
python -m client.client
```

A integração do cliente com o protocolo do servidor ainda está em andamento.
