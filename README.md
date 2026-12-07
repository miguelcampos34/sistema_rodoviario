# Sistema de Gestão Rodoviária

Descrição 
O projeto consiste no desenvolvimento de um sistema completo, em Python, destinado à gestão 
de uma companhia de transporte rodoviário. Originou-se de um código inicial que representava, 
por meio da Programação Orientada a Objetos (POO), pessoas, funcionários, passageiros, 
motoristas, atendentes e ônibus. Esse código foi corrigido, refatorado e ampliado, até resultar 
em uma aplicação desktop organizada em camadas. 
A solução divide-se em duas partes, que se comunicam por meio de HTTP/JSON. O backend, 
construído com Django, Django REST Framework e banco de dados SQLite, reúne os modelos, 
as regras de negócio, as validações e a persistência dos dados, além de disponibilizar uma API 
REST. O frontend, desenvolvido em Tkinter, oferece a interface gráfica (menu lateral, painel de 
controle, tabelas, formulários, busca e filtros) e limita-se a consumir essa API para consultar, 
cadastrar, editar e excluir informações. 
As classes originais tiveram sua finalidade preservada e foram reorganizadas. A classe Pessoa 
deu lugar a uma estrutura na qual Funcionario é a base de Motorista e Atendente; Passageiro 
mantém os dados pessoais, a idade e a condição de PCD; e Onibus passou a representar as 
modalidades interestadual e rodoviária (de preço fixo). Para completar o domínio, foram criadas 
as classes Viagem, Passagem, Rota e MovimentoFinanceiro. A herança múltipla com 
Companhia, responsável pelos erros do código original, foi substituída por relacionamentos 
entre as entidades. 
Justificativa 
O tema foi escolhido pela possibilidade de aplicar os conceitos de POO a um problema do 
cotidiano. Uma companhia de transporte envolve diferentes tipos de pessoas, funcionários, 
veículos, passageiros e serviços, o que a torna um cenário adequado ao emprego de classes, 
atributos, métodos e herança. 
O código inicial continha falhas que impediam seu funcionamento, entre as quais herança 
múltipla mal resolvida, construtores e chamadas a super() incorretos, variáveis utilizadas sem 
declaração e métodos sem efeito, como o de gratuidade da passagem. A correção e a 
refatoração desse código possibilitaram a prática de organização e estruturação de software. 
Além disso, a gestão de uma companhia real exige o controle integrado de passageiros, 
funcionários, frota, viagens, passagens e finanças. A concentração das regras no backend evita 
inconsistências, como a venda de passagens acima da capacidade do ônibus, a alocação de um 
motorista em duas viagens simultâneas e o cálculo do valor das passagens por critérios distintos, 
além de facilitar alterações e ampliações futuras. 
Funcionalidades 
O sistema desenvolvido apresenta as funcionalidades e estruturas descritas a seguir. 
1 Gestão da companhia 
• Cadastro do nome, da quantidade de funcionários, da verba disponível, do salário base e 
da política salarial; 
• Cadastro e gerenciamento de rotas (origem, destino, distância e duração); 
• Livro financeiro que registra cada movimento (receita de passagem, estorno, folha e 
ajustes) e o saldo após cada um; 
• Pagamento da folha mensal por competência, debitado da verba, sem possibilidade de 
pagamento em duplicidade. 
2 Gestão de passageiros 
• Cadastro de nome, CPF, telefone, idade e condição de PCD, com edição e exclusão; 
• Compra de passagens e consulta ao histórico de passagens do passageiro; 
• Gratuidade automática para passageiros com 65 anos ou mais, com até 5 anos ou PCD, 
calculada em um único ponto do código (em substituição ao antigo método 
nao_pagantes()). 
3 Gestão de funcionários 
• Motoristas: nome, CPF, telefone, CNH, categoria da CNH e salário; 
• Atendentes: nome, CPF, telefone e salário; 
• Visão geral com filtro por categoria, busca, edição e exclusão. 
4 Gestão de ônibus 
• Cadastro com número de identificação, tipo, capacidade, assentos ocupados e preço da 
passagem; 
• Consulta de assentos disponíveis, atualizados automaticamente a cada venda, 
cancelamento ou mudança de estado da viagem. 
5 Viagens interestaduais e rodoviárias 
• Origem, destino, distância, duração, motorista, ônibus, preço e horário de partida (a 
chegada é calculada); 
• Nas viagens rodoviárias, utiliza-se o preço fixo do ônibus rodoviário; 
• Ciclo de vida composto pelos estados agendada, em andamento, concluída e cancelada; 
o cancelamento de uma viagem estorna as passagens ativas; 
• Venda e cancelamento de passagens, com escolha opcional do assento, e lista de 
passageiros da viagem. 
6 Regras de negócio e validações (no backend) 
• CPF válido e único; validação de telefone e CNH; campos obrigatórios; 
• Rejeição de valores negativos em salários, verba e preços; 
• A quantidade de passageiros não ultrapassa a capacidade do ônibus, e um mesmo 
assento não é vendido duas vezes; 
• Motorista e ônibus não podem ter viagens simultâneas, e apenas a CNH das categorias D 
ou E habilita a condução de ônibus; 
• Operações incompatíveis com o estado da viagem são bloqueadas; 
• A verba nunca fica negativa, e todo ajuste gera um lançamento registrado. 
7 Interface gráfica 
• Menu lateral com ícones e painel de controle com indicadores de funcionários, 
passageiros, ônibus, viagens, verba, receita e folha; 
• Tabelas ordenáveis, formulários de cadastro e edição, busca, filtros, confirmações e 
mensagens de erro; 
• Tratamento de falhas de conexão, autenticação e validação, bem como de registros 
inexistentes e respostas inválidas da API. 
8 Instalação e testes 
• Scripts de inicialização para Windows (.bat) e Linux/macOS (.sh), que criam o ambiente 
virtual, instalam as dependências, preparam o banco de dados e iniciam o backend e o 
frontend; 
• Documentação e testes automatizados do projeto. 
Temas abordados 
Tema 
Foram abordados principalmente conceitos de Programação Orientada a Objetos e de 
engenharia de software, entre os quais: 
Aplicação no projeto 
Classes e objetos 
Entidades como Passageiro, Funcionario, Motorista, Atendente, Onibus, 
Viagem e Passagem. 
Atributos e métodos 
Dados de cada entidade e comportamentos como o cálculo do valor da 
passagem e a venda e o cancelamento de passagens. 
Herança 
Motorista herda de Funcionario; Atendente constitui uma especialização 
de Funcionario. 
Construtor __init__ e 
encapsulamento 
Inicialização dos objetos e emprego de propriedades para expor valores 
calculados (por exemplo, assentos disponíveis). 
Reutilização de código 
Classes-base e uma base comum de modelos, que valida os dados a 
cada salvamento. 
Princípios SOLID 
Regras puras, modelos, serviços, API e interface separados, cada qual 
com uma única responsabilidade. 
API REST e cliente-servidor 
Recursos, verbos HTTP e códigos de status na comunicação entre o 
Tkinter e o Django. 
Banco de dados e ORM 
Relacionamentos entre entidades, migrações e SQLite. 
Tema 
Aplicação no projeto 
Validação e tratamento de 
exceções 
Validação em várias camadas e conversão dos erros em mensagens 
compreensíveis ao usuário. 
Transações 
Operações compostas executadas de forma atômica, como a venda de 
passagem e a atualização da verba. 
Interface gráfica 
Componentes reutilizáveis, tema visual e chamadas de rede em threads, 
para que a janela não trave. 
Testes automatizados 
Testes das regras de negócio, do cliente da API e das operações do 
backend. 
Tecnologias 
O projeto utiliza os seguintes recursos e tecnologias: 
• Python 3.9+: linguagem principal; 
• Tkinter / ttk: interface gráfica desktop; 
• Django: backend, modelos, validações e ORM; 
• Django REST Framework: API REST; 
• SQLite: banco de dados; 
• HTTP/JSON: comunicação entre frontend e backend; 
• Programação Orientada a Objetos: classes, objetos, herança, métodos, atributos e 
construtores; 
• Scripts .bat e .sh e ambiente virtual (venv): instalação e execução automatizadas; 
Bibliotecas 
Bibliotecas externas (arquivo requirements.txt): 
• Django (4.2 a 5.x): framework do backend; 
• djangorestframework (3.14 ou superior): API REST; 
• requests (2.31 ou superior): cliente HTTP utilizado pelo frontend. 
Biblioteca padrão do Python: tkinter, threading, queue, subprocess, dataclasses, decimal, 
datetime, re, os, pathlib, hmac, itertools, unittest e unittest.mock.
