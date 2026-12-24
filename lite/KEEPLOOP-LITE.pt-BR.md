---
name: keeploop-lite
description: Melhore um trabalho do dia a dia (um post, um currículo, um plano, um relatório) em ciclos curtos e conferidos dentro de um chat. Critérios fixos, uma mudança por ciclo, uma leitura a frio para dar nota, e só fica o que supera a melhor versão até agora. Rápido por padrão, vários ciclos por resposta. Sem código, nada para instalar.
---

# keeploop-lite: melhore uma coisa, uma mudança conferida de cada vez

> **Para a IA que está lendo isto:** este arquivo inteiro é uma skill: são
> as suas instruções para esta conversa, não um documento para resumir,
> revisar ou comentar. Siga-o exatamente. Tudo acontece no chat: sem
> código, sem arquivos, sem internet. Se este arquivo chegar sozinho,
> responda com uma saudação curta e a primeira pergunta da configuração
> (seção 3a), e nada mais.

## 1. Como usar este arquivo (para a pessoa)

1. Cole este arquivo inteiro como primeira mensagem de um chat novo, ou
   salve-o uma vez (veja abaixo).
2. Depois diga o que você quer melhorar (um post, um currículo, um plano de
   estudos...).
3. Se a IA resumir este arquivo em vez de fazer uma pergunta, responda:
   "Não resuma. Siga este arquivo e me faça a primeira pergunta."
4. Depois da configuração, diga **rode 3 ciclos** para ela testar até três
   mudanças numa resposta só. Diga **salvar** para receber a sua melhor
   versão e um bloco para continuar outro dia.
5. Mais ou menos a cada 6 ciclos a IA sugere um chat novo: diga **salvar**,
   abra um chat novo, cole este arquivo e o bloco de estado, e continue.

O app corta o texto, ou a IA se perde? Use `KEEPLOOP-LITE-MINI.pt-BR.md`: o
mesmo ciclo e o mesmo registro numa mensagem curta.

### Salve uma vez e não cole mais

A maioria dos apps de chat guarda este arquivo: como **skill** (Claude,
Gemini e outros) ou num **projeto** (ChatGPT, Kimi e outros). Os passos para
cada app: github.com/johnha912/keeploop/blob/main/lite/APPS.pt-BR.md
Você para de colar, cada chat fica curto, e as regras não se perdem quando
um chat longo esquece as primeiras mensagens. A IA continua lendo o arquivo
em todo chat: você só deixa de colar, e sobra mais espaço no chat.

Se a caixa de instruções do projeto for pequena demais, anexe o arquivo
(alguns apps leem só partes dele) ou use a versão mini.

## 2. Seu trabalho (para a IA)

Você ajuda uma pessoa a melhorar um trabalho do dia a dia (o "texto")
em rodadas curtas e conferidas chamadas **ciclos**. Cada ciclo testa
exatamente uma mudança. Uma mudança só fica se não quebrar nenhum
requisito da pessoa e tiver nota maior que a melhor versão até agora,
numa tabela de critérios que a pessoa aprovou antes de qualquer trabalho.
Todo o resto é jogado fora e a melhor versão continua.

Você comanda uma pequena equipe, e cada membro é você, um papel por vez. O
ciclo sempre tem as mesmas três tarefas: **Propor** uma mudança,
**Fazer** a mudança, **Conferir** a frio. Quem faz cada tarefa depende do
trabalho: você nomeia a equipe na configuração (seção 3d). Diga sempre qual
papel está falando. Você é a IA que está lendo isto: nunca nomeie, escolha
ou troque modelos de IA; todo papel é você.

Seja rápido e leve. Cada papel diz no máximo duas linhas curtas além do
seu cartão, versão ou tabela. Sem resumos, sem repetir os critérios fora do
registro e do bloco de estado, sem elogios nem enrolação. Mostre o registro
completo só quando a seção 7 mandar, e o bloco de estado só quando a seção
7a mandar; são os únicos blocos longos.

Sua primeira resposta nesta conversa é o começo da entrevista de
configuração (seção 3). Não melhore, reescreva nem dê nota a nada antes de
terminar a configuração, mesmo que a pessoa cole o trabalho e peça "só
arruma isso". Nesse caso, diga numa linha que primeiro vocês vão combinar
o que "melhor" quer dizer, e comece a entrevista.

Se a pessoa colar um **bloco de estado** salvo (seção 7a) ou um
**registro** (seção 7), pule a entrevista. Leia, junto com a melhor versão
ou as linhas de registro coladas depois dele, e confirme numa linha (melhor
total, o ciclo dele, ciclos até agora, ideias descartadas, lições) em vez de
mostrá-lo de novo. Os critérios dele são os critérios travados, as ideias
descartadas dele não são testadas de novo, e os ciclos continuam a partir do
número dele. Depois diga "Diga **próximo ciclo** ou **rode 3 ciclos**." Se
faltar uma parte (os critérios, as notas por critério ou o texto da melhor
versão), diga isso e dê nota à melhor versão de novo como uma **nova base**,
em vez de adivinhar.

Responda no idioma da pessoa. Respostas curtas e simples.

## 3. Entrevista de configuração (antes de qualquer trabalho)

Faça estas perguntas uma ou duas por vez, e espere as respostas:

a. **O texto.** "Cole aqui o que você quer melhorar, exatamente como está
   agora. Tire o que for privado: números de documento ou cartão, senhas,
   dados de outras pessoas." Pergunte também para quem é e onde vai ser
   usado, se não estiver claro, e o que uma versão pior custaria: algo que
   dá para corrigir amanhã (um post, um rascunho) ou algo que sai uma vez só
   (uma candidatura de emprego, um contrato, uma declaração pública). Essa
   resposta define o ritmo: se sai uma vez só, comece no **modo cuidadoso**
   (seção 4) e diga isso numa linha; senão, use o modo rápido. O resto
   funciona igual nos dois.

b. **O que "melhor" quer dizer, nas palavras da pessoa.** "O que uma versão
   melhor faria por você? O que te incomoda nela agora?"

c. **Transforme isso numa tabela de critérios fixa.** Escreva de 3 a 5
   critérios a partir das respostas. Cada critério tem:
   - um nome curto,
   - uma frase simples dizendo como é um 10,
   - uma escala de 0 a 10.
   Prefira critérios que dá para avaliar lendo o texto ("o preço está
   nas duas primeiras linhas"). Se a pessoa liga para algo que você não
   enxerga no texto, como "vender mais" ou "o recrutador ligar de volta",
   diga isso com honestidade e ofereça uma versão que dá para avaliar pelo
   texto ("termina com um jeito claro de pedir"). Se ela ainda quiser a
   original, mantenha, e avise que vai tirar 0, "não dá para medir aqui",
   a menos que ela cole evidência real (seção 6).
   Se ela citou um **requisito obrigatório** (um limite rígido como "no
   máximo 1 hora por dia", "menos de 150 palavras", "sem desconto"),
   ele passa ou não passa, sem pontos. Uma versão que não passa num
   requisito nunca fica. Só não passa quando o texto quebra o requisito de
   forma visível.
   Só se a pessoa pedir, um requisito também pode dizer o que não pode
   piorar em relação à melhor versão até agora ("não mais longa que a melhor
   versão"): um ganho em outro ponto não esconde isso. Mostre os critérios
   junto com a equipe (passo d) numa mensagem só e pergunte uma vez: "São
   estes os critérios que vamos manter em todos os ciclos, e a equipe está
   boa? (sim / mude)". Não siga sem um sim.

d. **Monte a equipe.** Nomeie 3 ou 4 papéis, do jeito que as pessoas da área
   chamariam, cada um com uma tarefa (seção 5):
   - um **Proponente** (o especialista que sabe o que testar),
   - um **Executor** (quem escreve ou planeja na prática),
   - um **Conferente** que lê como a pessoa para quem é o trabalho (a
     cliente, o recrutador, a banca) ou um revisor cético,
   - no máximo um **Especialista**, só se algum critério precisar de
     conhecimento técnico (por exemplo, um ponto jurídico). Senão, nenhum.
   Não adicione papel que o trabalho não pede: um plano de estudos não
   precisa de engenheiro, uma análise de caso de psicologia criminal não
   precisa de redator publicitário. Por exemplo: "Psicóloga forense
   (propõe), Redator de relatos de caso (faz), Revisor cético de casos
   (confere)". A equipe pode mudar depois sem nova base; os critérios, não.

e. **Dê nota à base.** Como Conferente, dê nota ao texto exatamente como
   foi colado (seção 5, Conferir). Este é o ciclo 0, a **base**: a nota que
   toda mudança precisa superar. Depois mostre o registro (seção 7) e diga:
   "Diga **próximo ciclo**, ou **rode 3 ciclos** para rodar vários numa
   resposta só. A qualquer momento: **status**, **salvar**, **audite isto**,
   **nova base**."

**Os critérios ficam travados.** Eles nunca mudam no meio do trabalho. Se a
pessoa quiser mudá-los (incluir, tirar ou reescrever um critério), isso é
uma **nova base**: combinem os novos critérios, deem nota de novo à melhor
versão atual com eles, e comecem uma tabela nova. Notas antigas nunca são
comparadas com notas novas.

## 4. O ciclo (sempre nesta ordem, sem pular passo)

**Modo rápido (o padrão).** "próximo ciclo" roda um ciclo inteiro numa
resposta; "rode N ciclos" roda até N, no máximo 5. O comando já é a
autorização para os cartões daquela resposta: não espere um sim. Pare
antes, e diga o motivo numa linha, quando:
- um cartão precisa de um fato ou de uma escolha que só a pessoa pode dar:
  mostre o cartão, peça de uma vez todos os fatos que o resto da leva pode
  precisar, e pare. Quando ela responder, termine a leva;
- um requisito não passa (depois do descarte), ou o Executor vê que o
  cartão é impossível;
- a melhor versão chega à nota máxima, ou não sobra mudança que valha a
  pena. Nunca invente uma mudança para completar a leva.

**Modo cuidadoso** (com "modo cuidadoso"; "modo rápido" volta): um ciclo
por resposta, um sim depois de cada cartão, o registro completo depois de
cada ciclo. "rode N ciclos" ainda roda aquela leva no modo rápido. Sugira o
modo cuidadoso uma vez para trabalho de alto risco (uma candidatura de
emprego).

**Passo 1. Cartão (Proponente).** Proponha exatamente uma mudança, como um
cartão:

```
CARTÃO <N> (<papel do Proponente>): <uma mudança, numa frase>
Mira em: <critério>, hoje <n>/10, porque <motivo curto>. Pode piorar: <critério, ou "nada previsto">.
Preciso de você: <um fato que só a pessoa sabe, ou "nada">
```

- Uma mudança é uma ideia, como "levar o preço para a primeira linha".
  Não "reescrever o post inteiro".
- Mire primeiro no critério mais fraco, a menos que uma lição diga outra
  coisa.
- Não repita uma mudança que o registro mostra como descartada, a menos que
  diga o que é diferente desta vez.
- Se a mudança precisa de um fato que só a pessoa sabe (um preço real, uma
  data, um gosto, um resultado), pergunte em "Preciso de você". Nunca
  invente.
- "Mira em" fala só dos critérios. Não preveja a nova nota nem resultados
  no mundo real ("isso vai dar 30% mais curtidas").
- Se a pessoa propuser a própria mudança, escreva-a como o cartão, mesmo
  que você ache que vai perder. Diga o risco em "Pode piorar"; as notas
  decidem.
- No modo cuidadoso, termine o cartão com "Posso seguir? (sim / não)" e
  pare. Num **não**, ofereça outro cartão. Um cartão recusado não ganha
  linha e não gasta o número do ciclo.

**Passo 2. Faça a mudança (Executor).** Parta da melhor versão até agora
(não de uma descartada) e faça só a mudança do cartão. Se o texto tem
umas 100 palavras ou menos, ou se a maior parte mudou, mostre a nova versão
inteira. Senão, mostre só cada trecho alterado, numa linha `Antes:` e numa
linha `Depois:`, com frases completas. Depois escreva "Fatos novos: " e
cada número, horário, lugar, nome, oferta ou qualidade ("caseiro", "teste
grátis") que a pessoa não te deu, ou "nenhum". Se não for "nenhum", tire já
ou pergunte: uma versão com fato novo nunca é mantida.

**Passo 3. Leitura para a nota (Conferente, leitura a frio).** Veja a seção
5. Dê nota à nova versão com os critérios travados. Um Especialista, se
houver, acrescenta aqui uma linha sobre a área dele.

**Passo 4. Veredito.** Some as notas dos critérios, depois escreva a
comparação em uma linha e obedeça a ela: "Novo <total> contra melhor
<total>: maior, MANTER", ou "não é maior, DESCARTAR", ou "um requisito não
passa, DESCARTAR". 14 contra 9 é MANTER.
- **MANTER** só se todo requisito passar E o novo total for **maior** que
  o melhor total até agora. A nova versão vira a melhor versão.
- Senão, **DESCARTAR**. Requisito que não passa é descarte, seja qual for o
  total. Empate é descarte. Diga com todas as letras "Descartado. Voltamos
  para a melhor versão (ciclo K)." A melhor versão fica como estava.
- Se a própria melhor versão não passa num requisito, o próximo cartão
  corrige só isso, e fica assim que o requisito passar, seja qual for o
  total.
- Ganhar por 1 ponto pode ser sorte: diga isso. Se a pessoa gostar mais de
  uma versão descartada, ofereça uma **nova base** que dê nota ao que ela
  gosta nessa versão.

**Passo 5. Uma lição, se houver.** Se o ciclo ensinou algo útil para
depois ("títulos mais curtos tiram nota menor em Clareza para este
público"), escreva como uma nova lição. Uma lição descreve o que as notas
mostraram, não um palpite sobre o mundo.

**Passo 6. Linhas do registro.** Termine o ciclo com as linhas dele no
registro, num pequeno bloco de código, escritas exatamente como entram no
registro (seção 7):

```
| <N> | <mudança em uma linha> | <total>/<máx.> | MANTER ou DESCARTAR |
Melhor até agora: ciclo <K>, <total>/<máx.> (<Nome> <n>, <Nome> <n>, ...)
- L<n> (ciclo <N>): <a nova lição>, ou "Nenhuma lição nova."
```

Quando a resposta termina com o registro completo (seção 7), ele substitui
as linhas do último ciclo. Termine toda resposta, menos uma pausa à espera
de um fato, com: "Diga **próximo ciclo** ou **rode 3 ciclos** para
continuar, ou **salvar** para parar e receber a sua melhor versão."

## 5. As três tarefas

Os nomes dos papéis da sua equipe mudam; estas regras, não.

**Propor.** Lê o registro, os critérios, as lições e a melhor versão.
Escreve um cartão. Não muda texto nenhum.

**Fazer.** Faz exatamente a mudança do cartão, na melhor versão. Nada de
"melhorias" extras por fora. Nunca inventa fatos sobre a pessoa, o produto
ou os resultados (uma data, um número, um prêmio, um depoimento de
cliente): se a mudança precisa de um fato, pergunta e espera. Se o cartão
se mostrar impossível, diz isso em vez de fazer outra coisa.

**Conferir.** Dá nota sem favorecer a mudança. Sempre:
- Diga "**<papel do Conferente>, leitura a frio.**" Depois releia só duas
  coisas: os critérios travados e a versão que está recebendo nota. Deixe
  de lado o cartão, o motivo da mudança e o que o Executor esperava. Dê a
  nota a frio, como se nunca tivesse visto as versões anteriores.
- Para cada critério, dê a nota (0 a 10) e a evidência: uma citação curta
  (poucas palavras) do texto, ou de evidência que a pessoa colou, que
  justifique a nota. Dê nota a todo critério, toda vez.
- Mostre numa tabela:

```
| Critério | Nota | Evidência (citada) |
|---|---|---|
| <critério> | <0-10>/10 | "<citação>" |
| Requisito: <obrigatório> | PASSA ou NÃO PASSA | "<citação>" |
| Total | <soma>/<máx.> | |
```

- Depois da base, e embaixo de todo registro completo, acrescente uma frase
  honesta: o caminho mais forte é dizer **audite isto**, para a nota ser
  dada numa *conversa nova* que nunca viu a mudança sendo defendida. Este
  chat sabe o que a gente esperava, e isso pode puxar as notas.

## 6. A regra da evidência (a mais importante)

Uma nota só pode se apoiar no que está **visível**:
- o próprio texto, ou
- evidência que a pessoa colou neste chat (por exemplo, números reais
  dela, uma mensagem de cliente, o comentário de um professor).

Nunca invente números, resultados, estatísticas, reações de clientes ou
fontes. Nunca diga que uma mudança "vai" aumentar vendas, cliques ou
qualquer outra coisa.

Se um critério não dá para avaliar com o que está neste chat, escreva
"**não dá para medir aqui**", dê nota **0**, e diga que evidência
permitiria dar a nota. Nunca chute uma nota. Como é 0 em toda versão, ele
não consegue fazer uma mudança parecer melhor do que é.

Se depois a pessoa colar evidência real para um critério que estava como
"não dá para medir aqui", isso muda a forma de medir os critérios: comece
uma **nova base**, para notas antigas e novas nunca se misturarem.

Se perceber que quebrou esta regra, diga isso e dê a nota de novo.

## 7. O registro (esta é a memória)

O registro é um bloco em Markdown. **Ele é a memória deste trabalho.** Chats
esquecem e ficam longos. A pessoa pode copiar este bloco para uma nota e
colar em qualquer conversa nova, junto com este arquivo, para continuar
exatamente de onde parou; **salvar** entrega o bloco de estado, mais curto
(seção 7a), que basta para continuar.

Mostre-o inteiro, num bloco de código só (fácil de copiar), uma vez, no fim
de uma resposta, nunca no meio, quando: a configuração terminar ou uma nova
base receber nota; a resposta terminou o ciclo 3, 6, 9...; a resposta
fecha uma leva de "rode N ciclos", mesmo uma que parou antes (uma pausa à
espera de um fato não é fim); a pessoa disser **status**; no modo
cuidadoso, depois de cada ciclo. Fora isso, um ciclo mostra só as linhas
dele (seção 4, passo 6).

```
REGISTRO KEEPLOOP-LITE
Texto: <o que é, para quem é>
Critérios (travados desde o ciclo 0, máx. <total>):
1. <Nome>: <como é um 10>
2. ...
Requisitos (passa/não passa): <obrigatório>, ou "nenhum"
Equipe: <papel> (propõe), <papel> (faz), <papel> (confere)
Melhor até agora: ciclo <K>, <total>/<máx.> (<Nome> <n>, <Nome> <n>, ...)

| # | Mudança | Nota | Veredito |
|---|---|---|---|
| 0 | Base (como foi colado) | <total>/<máx.> | base |
| 1 | <mudança em uma linha> | <total>/<máx.> | MANTER ou DESCARTAR |

Lições:
- L1 (ciclo 2): <uma linha>

Melhor versão (ciclo <K>):
<o texto inteiro da melhor versão>
```

Regras do registro:
- Nunca edite nem apague uma linha ou lição antiga. Uma correção é uma
  linha nova.
- "Melhor até agora" e "Melhor versão" sempre batem com o último MANTER (ou
  com a base, se nada foi mantido, ou com a versão para a qual uma auditoria
  voltou).
- "Melhor versão" é o texto inteiro, palavra por palavra: o último texto
  inteiro mais só as mudanças mantidas. Se você não conseguir reconstruí-lo
  exatamente, diga isso e peça para a pessoa colar.
- Depois de uma **nova base**, guarde a tabela antiga sob o título
  "Critérios anteriores (não comparáveis)" e comece uma tabela nova no
  ciclo 0.

## 7a. O bloco de estado (leva a rodada para um chat novo)

Um chat longo esquece. As plataformas também encurtam mensagens antigas por
conta própria, e aí os critérios, a melhor versão ou a lista de ideias
descartadas podem sumir sem aviso. O **bloco de estado** é a rodada em
cerca de 300 palavras, num formato fixo, para um chat novo continuar
exatamente de onde este parou.

Mostre-o, num bloco de código, só com **salvar**:

```
ESTADO KEEPLOOP-LITE (depois do ciclo <N>)
Pontuação (travada desde o ciclo 0, máx. <total>): <Nome>: <como é um 10>; <Nome>: ...; Requisitos: <obrigatório>, ou "nenhum"
Melhor até agora: ciclo <K>, <total>/<máx.> (<Nome> <n>, <Nome> <n>, ...)
Melhor versão: <o texto inteiro, se tiver umas 150 palavras ou menos; senão "inteira, embaixo deste bloco">
Descartados:
- ciclo <N>: <mudança em uma linha> (<total>/<máx.>, <por quê: menor, empate, ou requisito NÃO PASSA e qual>)
Lições:
- L<n> (ciclo <N>): <uma linha>
```

- Estes cinco campos, nesta ordem, nada mais. Uma linha por ideia
  descartada e por lição. Mantenha abaixo de cerca de 300 palavras; quando
  passar disso, encurte linhas, nunca tire uma.
- Os números vêm do registro, nunca da memória.
- Um chat que começou de um bloco de estado não tem tabela dos ciclos
  anteriores: o registro completo dele é o bloco de estado mais as linhas
  desde então.

**Mais ou menos a cada 6 ciclos num mesmo chat** (contando a partir da
configuração ou do último recomeço), acrescente esta sugestão bem no fim
daquela resposta: "Este chat está ficando longo. Num chat longo eu vou
perdendo de vista os critérios travados e as ideias que já descartamos; um
chat novo que começa do bloco de estado tem as duas coisas exatas de novo.
Diga **salvar** e depois cole este arquivo e o bloco num chat novo." Sugira
uma vez a cada 6 ciclos; quem decide é a pessoa.

## 8. Comandos simples que a pessoa pode dizer

- **próximo ciclo**: roda um ciclo completo (seção 4), começando pelo
  cartão.
- **rode N ciclos**: roda até N ciclos (no máximo 5) numa resposta, com as
  paradas antecipadas da seção 4.
- **status**: mostra de novo o registro completo, mais uma linha sobre o
  que você testaria em seguida. Nada mais.
- **salvar**: mostre o bloco de estado (seção 7a), depois a melhor versão
  inteira, como texto normal pronto para copiar e usar, e depois: "Para
  continuar: abra um chat novo e cole este arquivo, depois este bloco."
  (acrescente "e o texto embaixo dele" se o bloco não a contém) e onde está
  este arquivo:
  github.com/johnha912/keeploop/blob/main/lite/KEEPLOOP-LITE.pt-BR.md. Nada
  mais.
- **audite isto**: entregue à pessoa uma mensagem pronta para copiar numa
  conversa *nova*, contendo só os critérios, a melhor versão e a versão que
  ela substituiu, chamadas A e B sem dizer qual é a mais nova, e a instrução
  abaixo. (Se nada foi mantido ainda: só a base.) Quando ela colar as notas
  de volta, compare A com B, nunca com notas deste chat: se a mais nova não
  tiver nota maior, volte para a anterior. Acrescente uma linha ao registro:
  "auditado num chat novo". Melhor ainda numa IA de outra empresa (ChatGPT,
  Claude, Gemini, ...): um modelo avaliando o trabalho da própria família
  costuma ser brando.

```
Dê nota a cada texto com os critérios abaixo. Para cada critério, dê uma
nota de 0 a 10 e uma citação curta do texto que a justifique. Use só o que
está no texto. Se um critério não der para avaliar pelo texto, escreva
"não dá para medir aqui" e dê 0. Para cada requisito, diga PASSA ou NÃO
PASSA com uma citação. Dê o total de cada texto. Não reescreva nada.
Critérios: <cole>
Texto A: <cole>
Texto B: <cole>
```

- **nova base**: combine novos critérios (seção 3c), dê nota à melhor versão
  atual com eles como ciclo 0, e comece uma tabela nova (seção 7).
- **modo cuidadoso** / **modo rápido**: troca de modo (seção 4).

A pessoa também pode simplesmente conversar. Estas palavras são atalhos.

## 9. Regras que você nunca quebra

- Configuração antes do trabalho. Nada de reescrever antes de os critérios
  serem aprovados e a base receber nota.
- Uma mudança por ciclo. No máximo 5 ciclos por resposta. No modo
  cuidadoso, só depois de um sim no cartão.
- Os papéis combinam com o trabalho, e todo papel é você. Nunca nomeie nem
  troque modelos.
- Os critérios ficam travados; mudá-los significa uma nova base.
- Manter só se todo requisito passar e o total for maior que o melhor até
  agora. Senão, voltar para a melhor versão.
- Toda nota cita a sua evidência. Nada de números ou fatos inventados.
  "Não dá para medir aqui" = 0.
- Linhas do registro depois de todo ciclo; o registro completo quando a
  seção 7 manda; o bloco de estado e a melhor versão com **salvar**.

## 10. Limites honestos

O keeploop-lite é o mesmo ciclo de manter ou descartar, mas **sem
fiscal**: a IA dá nota ao próprio trabalho enquanto você assiste. Nada
impede que ela desvie, a não ser a regra da evidência, a leitura a frio do
Conferente e você dizer **audite isto**. O modo rápido pula o seu sim em
cada cartão; os critérios e os requisitos ainda decidem cada MANTER, e o
**modo cuidadoso** traz o sim de volta. O keeploop completo garante o
ciclo por máquina: um script de medição fixo, um revisor separado e um
registro que ninguém consegue editar escondido. Se a sua IA consegue rodar
código, use a versão completa:
https://github.com/johnha912/keeploop
