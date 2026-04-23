#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera copy_2_0_enhanced.pdf"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from gen_utils import *

OUT = os.path.join(os.path.dirname(__file__), 'copy_2_0_enhanced.pdf')

def build():
    doc = make_doc(OUT, 'Copy 2.0 Enhanced — Cative')
    story = []

    # CAPA
    cover_page(story,
        title='Copy 2.0 Enhanced',
        subtitle='Metodologia de Copywriting Avancado para Performance',
        version='Versao 3.0  |  Marco 2026',
        badge='Cative Original  +  Copy Squad  +  Hormozi Squad  +  Advisory Board',
        bg=COPY_BG, acc=COPY_ACC)

    # SUMARIO EXECUTIVO
    story += [
        h1('POR QUE EVOLUIR O COPY 2.0', bg=COPY_BG, fg=WHITE), sp(4),
        body('A metodologia Copy 2.0 original ja continha frameworks solidos — AIDA, PAS, BAB, PASTOR e outros 8. A versao Enhanced adiciona tres camadas estrategicas que a versao original nao possuia:'),
        sp(6),
        two_col(
            'O QUE JA TINHAMOS', [
                'Biblioteca de 12 frameworks (AIDA, PAS, BAB...)',
                'Estagios de funil definidos (6 niveis)',
                'Abordagens de copy (dor, beneficio, prova social...)',
                'Gatilhos mentais mapeados (10 triggers)',
                'Tipos de criativo catalogados',
                'Tons de voz (8 opcoes)',
            ],
            'O QUE ADICIONAMOS', [
                'Diagnostico de Consciencia (Schwartz — 5 niveis)',
                'Arquitetura da Oferta antes de escrever (Hormozi)',
                'Roteamento por especialista de copy por contexto',
                'RMBC — framework VSL moderno (Stefan Georgi)',
                'Grand Slam Offer Copy para paginas de oferta',
                '10 Regras de Controle de Qualidade (Kennedy)',
            ],
            l_bg=colors.HexColor('#ecf0f1'), r_bg=colors.HexColor('#d5f5e3')
        ),
        pb(),
    ]

    # SECAO 1 — DIAGNOSTICO DE CONSCIENCIA
    story += [
        h1('SECAO 1  —  DIAGNOSTICO DE CONSCIENCIA DE MERCADO', bg=COPY_BG),
        body('<b>Base: Eugene Schwartz — "Breakthrough Advertising" (1966)</b>'),
        sp(4),
        body('REGRA FUNDAMENTAL: Antes de escolher qualquer framework ou escrever uma linha de copy, voce PRECISA saber em que nivel de consciencia seu publico esta. O framework errado para o nivel errado desperdicara todo o seu orcamento de midia.'),
        sp(8),
    ]

    awareness_data = [
        [Paragraph('NIVEL', S['th']), Paragraph('ESTADO DO PROSPECT', S['th']),
         Paragraph('ESTRATEGIA DE HEADLINE', S['th']), Paragraph('FRAMEWORKS RECOMENDADOS', S['th']),
         Paragraph('ESPECIALISTA', S['th'])],
        [Paragraph('5\nMais Consciente', S['tdc']),
         Paragraph('Conhece seu produto e so precisa da oferta', S['td']),
         Paragraph('Lide com preco, oferta e urgencia', S['td']),
         Paragraph('Hook-Story-Offer, 4Ps, SLAP', S['td']),
         Paragraph('Dan Kennedy, Russell Brunson', S['td'])],
        [Paragraph('4\nProduto Consciente', S['tdc']),
         Paragraph('Conhece o produto mas nao esta convencido', S['td']),
         Paragraph('Lide com diferenciais e prova social', S['td']),
         Paragraph('FAB, 4Ps, PPCS, StoryBrand', S['td']),
         Paragraph('Joe Sugarman, Gary Bencivenga', S['td'])],
        [Paragraph('3\nSolucao Consciente', S['tdc']),
         Paragraph('Sabe que solucoes existem, nao conhece seu produto', S['td']),
         Paragraph('Lide com mecanismo unico ou big idea', S['td']),
         Paragraph('AIDA, StoryBrand, QUEST', S['td']),
         Paragraph('David Ogilvy, Todd Brown', S['td'])],
        [Paragraph('2\nProblema Consciente', S['tdc']),
         Paragraph('Sabe que tem um problema, nao conhece solucoes', S['td']),
         Paragraph('Lide com empatia e agitacao do problema', S['td']),
         Paragraph('PAS, BAB, PASTOR, SPIN', S['td']),
         Paragraph('Gary Halbert, John Carlton, Robert Collier', S['td'])],
        [Paragraph('1\nNao Consciente', S['tdc']),
         Paragraph('Nao sabe que tem o problema', S['td']),
         Paragraph('Lide com historia, curiosidade ou pattern interrupt', S['td']),
         Paragraph('Hook-Story-Offer, PASTOR, StoryBrand', S['td']),
         Paragraph('Eugene Schwartz, Jim Rutz', S['td'])],
    ]
    colws = [1.4*cm, 3.8*cm, 4*cm, 4*cm, 3.5*cm]
    t = Table(awareness_data, colWidths=colws, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COPY_BG),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 7), ('BOTTOMPADDING', (0,0), (-1,-1), 7),
        ('LEFTPADDING', (0,0), (-1,-1), 6), ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ('BACKGROUND', (0,4), (-1,4), colors.HexColor('#fdecea')),
    ]))
    story += [t, sp(8)]

    story += [
        h3('Como diagnosticar o nivel do seu publico:'),
        bul('Pesquise o que seu publico digita no Google sobre o tema'),
        bul('Leia comentarios em grupos, forums e concorrentes'),
        bul('Analise a linguagem dos depoimentos dos seus clientes'),
        bul('Pergunte diretamente: "Voce ja tentou resolver isso antes? Como?"'),
        bul('Verifique o historico de anuncios que performaram (niveis mais altos de consciencia respondem a CTAs diretos)'),
        pb(),
    ]

    # SECAO 2 — ARQUITETURA DA OFERTA
    story += [
        h1('SECAO 2  —  ARQUITETURA DA OFERTA ANTES DA COPY', bg=COPY_BG),
        body('<b>Base: Alex Hormozi — "$100M Offers" | Integracao com Copy Squad</b>'),
        sp(6),
        body('REGRA NOVA: Nenhum criativo deve ser escrito antes da Equacao de Valor estar resolvida. Copy sem oferta forte e maquiagem em cima de produto fraco.'),
        sp(8),
        colored_box('EQUACAO DE VALOR DE HORMOZI\nValor = (Resultado dos Sonhos x Probabilidade de Conquista) / (Demora x Esforco & Sacrificio)', bg=COPY_BG),
    ]

    offer_data = [
        [Paragraph('COMPONENTE', S['th']), Paragraph('COMO AUMENTAR', S['th']), Paragraph('APLICACAO EM COPY', S['th'])],
        [Paragraph('Resultado dos Sonhos\n(Numerador +)', S['tdb']),
         Paragraph('Pinte o cenario ideal em detalhes vivos e especificos', S['td']),
         Paragraph('Hook e headline devem abrir com o resultado, nao com o produto', S['td'])],
        [Paragraph('Probabilidade de Conquista\n(Numerador +)', S['tdb']),
         Paragraph('Cases, antes/depois, dados, garantia forte, sistema comprovado', S['td']),
         Paragraph('Prova social, credenciais, garantia no corpo do anuncio', S['td'])],
        [Paragraph('Demora para Ver Resultado\n(Denominador -)', S['tdb']),
         Paragraph('Quick wins nas primeiras 24-48h, marcos rapidos visiveis', S['td']),
         Paragraph('"Resultados na 1a semana", "em 3 sessoes", "hoje mesmo"', S['td'])],
        [Paragraph('Esforco & Sacrificio\n(Denominador -)', S['tdb']),
         Paragraph('Done-for-you, templates, sistema, sem precisar de X', S['td']),
         Paragraph('"Sem dieta", "sem cirurgia", "sem aprender tecnologia"', S['td'])],
    ]
    t = Table(offer_data, colWidths=[3.8*cm, 5.8*cm, 7.1*cm], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COPY_BG),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, colors.HexColor('#fef9e7')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 7), ('BOTTOMPADDING', (0,0), (-1,-1), 7),
        ('LEFTPADDING', (0,0), (-1,-1), 6), ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story += [t, sp(8)]

    story += [
        h3('Processo antes de escrever qualquer copy:'),
        bul('<b>Passo 1 — Resultado dos Sonhos:</b> Qual e a transformacao maxima que o cliente quer vivenciar?'),
        bul('<b>Passo 2 — Liste TODOS os obstaculos</b> entre o cliente e esse resultado'),
        bul('<b>Passo 3 — Crie UMA solucao para cada obstaculo</b> — isso vira o stack de bonuses/diferenciais'),
        bul('<b>Passo 4 — Engenharia da Garantia:</b> Como eliminar o risco percebido?'),
        bul('<b>Passo 5 — Nomeie a oferta:</b> [Numero] + [Adjetivo] + [Resultado] + [Janela de Tempo]'),
        sp(6),
        qt('Se voce nao consegue descrever claramente o resultado dos sonhos do seu cliente em uma frase, voce nao esta pronto para escrever copy. — Hormozi'),
        pb(),
    ]

    # SECAO 3 — PLAYBOOK POR MEDIO
    story += [
        h1('SECAO 3  —  PLAYBOOK POR MEDIO DE DISTRIBUICAO', bg=COPY_BG),
        body('Cada medio exige uma abordagem diferente. A versao Enhanced mapeia o especialista, o framework primario e as regras de formato para cada canal.'),
        sp(8),
    ]

    medios = [
        ('ANUNCIO ESTATICO / CARROSSEL', COPY_ACC,
         ['Nivel de consciencia: 2 ou 3 (Problema ou Solucao Consciente)',
          'Framework principal: PAS ou SLAP (hook agressivo)',
          'Estrutura: Hook (1-2 linhas) + Agitacao (2-3 linhas) + Solucao + CTA',
          'Limite de texto no criativo: maximo 20% da imagem',
          'Hook deve estar COMPLETO na imagem — nao dependa do texto da legenda',
          'CTA: especifico e com verbo de acao ("Clique e veja", nao "Saiba mais")',
          'Especialista: Gary Halbert (problema) ou Dan Kennedy (oferta direta)'],),
        ('VIDEO CURTO 15-30s / REELS', GREEN,
         ['Nivel de consciencia: qualquer — hook nos primeiros 3 segundos e obrigatorio',
          'Framework principal: Hook-Story-Offer ou SLAP',
          'Estrutura 15s: Hook (0-3s) + Problema ou Curiosidade (3-8s) + CTA (8-15s)',
          'Estrutura 30s: Hook (0-3s) + Story/Proof (3-22s) + Oferta + CTA (22-30s)',
          'NUNCA comece com logo ou apresentacao de marca — comece com o problema ou hook',
          'Especialista: Stefan Georgi (RMBC), Frank Kern, Dan Koe'],),
        ('VSL — VIDEO SALES LETTER', PURPLE,
         ['Nivel de consciencia: 1-3 (Nao Consciente a Solucao Consciente)',
          'Framework principal: RMBC (Relate-Mechanism-Benefits-Close)',
          'R — Relate: historia de identificacao (2-4 min)',
          'M — Mechanism: o que torna sua solucao diferente de TUDO que tentaram antes (3-5 min)',
          'B — Benefits: stack de beneficios com future-pacing emocional (4-6 min)',
          'C — Close: ancora de preco, garantia, urgencia, bonuses, CTA (3-5 min)',
          'Especialista: Stefan Georgi, Jon Benson, Todd Brown'],),
        ('LANDING PAGE / PAGINA DE VENDAS', BLUE,
         ['Framework principal: StoryBrand (hero = cliente) + 4Ps para estrutura',
          'Estrutura: Headline (promessa) + Sub (problema) + Lead + Credenciais + Prova + Oferta + Garantia + Urgencia + FAQ + CTA',
          'Above the fold: deve conter proposta de valor clara em < 6 segundos',
          'Prova social: antes/depois, numeros, depoimentos em video > texto',
          'Garantia: deve reduzir risco percebido ao maximo — mais forte do que voce acha confortavel',
          'Especialista: Dan Kennedy, Frank Kern, Russell Brunson'],),
        ('EMAIL SEQUENCE / NURTURE', TEAL,
         ['Nivel de consciencia: varia por sequencia — mapeie cada email no nivel correto',
          'Email 1 (Boas-vindas): Confirmar identidade + Entregar promessa + Definir expectativas',
          'Email 2-3 (Educacao): Ensinar algo de valor genuino antes de pedir qualquer coisa',
          'Email 4-5 (Prova): Stories de transformacao de clientes similares ao prospect',
          'Email 6+ (Oferta): CTA direto com urgencia real, nao artificial',
          'Especialista: Andre Chaperon (Soap Opera Sequence), Ben Settle, Ry Schwartz'],),
        ('LEGENDA DE POST SOCIAL / ORGANICO', ORANGE,
         ['Framework principal: Hook-Story-Offer ou BAB (para engajamento)',
          'Linha 1: Hook obrigatorio — interrompe o scroll. Pergunta, dado chocante ou declaracao bold',
          'Linha 2-3: Espaco em branco para "Ver mais"',
          'Corpo: historia curta ou dica de valor real (nao generica)',
          'CTA: comentario, compartilhamento ou link na bio — nao vender diretamente',
          'Hashtags: 5-15 de nicho (Instagram), 3-5 (LinkedIn), 2-3 (Twitter)',
          'Especialista: Dan Koe, Ben Settle'],),
    ]

    for titulo, cor, itens in medios:
        t_data = [[Paragraph(titulo, ParagraphStyle('mt', fontName='Helvetica-Bold',
            fontSize=10, textColor=WHITE, leading=14))]]
        tb = Table(t_data, colWidths=[CW])
        tb.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), cor),
            ('TOPPADDING', (0,0), (-1,-1), 8), ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('LEFTPADDING', (0,0), (-1,-1), 12), ('RIGHTPADDING', (0,0), (-1,-1), 12),
        ]))
        items_rows = [[Paragraph(f'• {it}', S['bullet'])] for it in itens]
        ti = Table(items_rows, colWidths=[CW])
        ti.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), LIGHT),
            ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 12), ('RIGHTPADDING', (0,0), (-1,-1), 12),
        ]))
        story += [KeepTogether([tb, ti, sp(8)])]

    story.append(pb())

    # SECAO 4 — FRAMEWORKS EXPANDIDOS
    story += [
        h1('SECAO 4  —  FRAMEWORKS COMPLETOS (ORIGINAL + NOVOS)', bg=COPY_BG),
        body('Todos os frameworks do Copy 2.0 original mantidos. Adicionados RMBC (Stefan Georgi), Grand Slam Offer Copy e Hook-Story-Offer como frameworks canonicos.'),
        sp(8),
    ]

    frameworks = [
        ('AIDA', 'Elias St. Elmo Lewis (1898)', 'Atencao → Interesse → Desejo → Acao',
         'Versatil, funciona em qualquer estagio de funil. Default universal.'),
        ('PAS', 'Dan Kennedy', 'Problema → Agitacao → Solucao',
         'Copy curta, ads, emails. Publico Problema Consciente (nivel 2).'),
        ('BAB', 'Classico direto', 'Antes → Depois → Ponte',
         'Posts, emails, depoimentos estilizados. Transicao de estado clara.'),
        ('FAB', 'Marketing de produto', 'Caracteristicas → Vantagens → Beneficios',
         'Produtos com features tecnicas. Nivel 3-4 de consciencia.'),
        ('4Ps', 'Henry Hoke Sr.', 'Imagem → Promessa → Prova → Acao',
         'Sequencia visual de persuasao. LPs e materiais graficos.'),
        ('PASTOR', 'Ray Edwards', 'Problema → Amplificar → Story → Transformacao → Oferta → Resposta',
         'Copy longa com storytelling. Nivel 1-2 de consciencia.'),
        ('QUEST', 'Classico', 'Qualificar → Entender → Educar → Estimular → Transicao',
         'Lead gen, educacao. Audiencia fria que precisa ser aquecida.'),
        ('SLAP', 'Moderno', 'Stop → Look → Act → Purchase',
         'Atencao rapida em ads. Audiencia mais consciente (3-5).'),
        ('StoryBrand', 'Donald Miller', 'Heroi (cliente) → Problema → Guia (marca) → Plano → CTA → Sucesso/Fracasso',
         'Posicionamento de marca, LPs, brand messaging. Qualquer nivel.'),
        ('SPIN', 'Neil Rackham', 'Situacao → Problema → Implicacao → Necessidade-payoff',
         'B2B, high-ticket, vendas consultivas. Nivel 2-3.'),
        ('RMBC', 'Stefan Georgi (NOVO)', 'Relate → Mechanism → Benefits → Close',
         'VSLs, videos longos, webinars. Padrao moderno de conversao em video.'),
        ('Hook-Story-Offer', 'Russell Brunson (NOVO)', 'Gancho → Historia → Oferta',
         'Social media, retargeting, videos curtos. Qualquer nivel de consciencia.'),
    ]

    fw_data = [[Paragraph(h, S['th']) for h in ['FRAMEWORK', 'ORIGEM', 'ESTRUTURA', 'QUANDO USAR']]]
    for fw in frameworks:
        fw_data.append([Paragraph(fw[0], S['tdb']), Paragraph(fw[1], S['td']),
                        Paragraph(fw[2], S['tdc']), Paragraph(fw[3], S['td'])])

    t = Table(fw_data, colWidths=[3*cm, 3.8*cm, 5.5*cm, 4.4*cm], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COPY_BG),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 6), ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ('BACKGROUND', (0,11), (-1,12), colors.HexColor('#d5f5e3')),  # novos
    ]))
    story += [t, pb()]

    # SECAO 5 — GATILHOS E 10 REGRAS
    story += [
        h1('SECAO 5  —  GATILHOS MENTAIS + 10 REGRAS DE QC', bg=COPY_BG),
    ]

    story += [
        h2('Gatilhos Mentais por Objetivo', COPY_BG),
        sp(4),
    ]
    triggers = [
        ['Gatilho', 'Objetivo', 'Aplicacao Pratica'],
        ['Escassez', 'Urgencia de acao', '"Apenas 10 vagas", "Ate sexta-feira"'],
        ['Urgencia', 'Acelerar decisao', '"Oferta expira em 24h", "Hoje apenas"'],
        ['Autoridade', 'Credibilidade', 'Credenciais, midias, numeros, especializacao'],
        ['Prova Social', 'Reducao de risco', 'Depoimentos, cases, numero de clientes'],
        ['Reciprocidade', 'Engajamento', 'Dar algo de valor antes de pedir qualquer coisa'],
        ['Novidade', 'Atencao', '"Novo metodo", "Nunca visto antes no Brasil"'],
        ['Exclusividade', 'Desejo de pertencer', '"Apenas para quem...", "Grupo seleto"'],
        ['FOMO', 'Medo de perder', '"Outros ja estao", "O mercado esta mudando"'],
        ['Curiosidade', 'Clique e leitura', '"O erro que 9 em 10 cometem", "O segredo que..."'],
        ['Compromisso', 'Consistencia', 'Microcomprometimentos progressivos'],
        ['Afeicao', 'Conexao emocional', 'Historia pessoal, vulnerabilidade, valores compartilhados'],
    ]
    t = Table(triggers, colWidths=[3.5*cm, 4*cm, 9.2*cm], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COPY_BG),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9), ('LEADING', (0,0), (-1,-1), 13),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 6), ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story += [t, sp(12)]

    story += [h2('10 Regras de Controle de Qualidade (Dan Kennedy + Copy Squad)', COPY_BG), sp(6)]
    regras = [
        ('1', 'Existe uma oferta clara?', 'O leitor deve saber EXATAMENTE o que esta sendo oferecido e por quanto'),
        ('2', 'Ha razao para responder AGORA?', 'Urgencia ou escassez real — nao artificial e percebida'),
        ('3', 'As instrucoes de acao sao claras?', 'Um CTA, um passo, zero confusao sobre o que fazer depois'),
        ('4', 'Ha rastreamento e accountability?', 'UTMs, pixels, heatmaps — tudo mensuravel'),
        ('5', 'O copy parece anuncio de mala direta?', 'Especifico, direto, orientado a resultado — nao vago nem sofisticado demais'),
        ('6', 'Existe follow-up planejado?', 'Sequencia de nurture para quem nao converteu imediatamente'),
        ('7', 'O copy e forte, nao vagamente hipnotico?', 'Specificity sells — dados, numeros, historias reais, nao cliches'),
        ('8', 'Os resultados governam?', 'O que o cliente acha irrelevante — o que os dados dizem e a verdade'),
        ('9', 'A oferta esta provada?', 'Prova social antes do lancamento se possivel — nunca lancamento sem prova'),
        ('10', 'O copy passou pelo teste "So what?"', 'Cada frase deve sobreviver a pergunta "e dai? por que eu me importo?"'),
    ]
    reg_data = [[Paragraph('#', S['th']), Paragraph('REGRA', S['th']), Paragraph('O QUE VERIFICAR', S['th'])]]
    for n, r, d in regras:
        reg_data.append([Paragraph(n, S['tdc']), Paragraph(f'<b>{r}</b>', S['td']), Paragraph(d, S['td'])])
    t = Table(reg_data, colWidths=[0.8*cm, 5.5*cm, 10.4*cm], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COPY_BG),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, colors.HexColor('#fef9e7')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('FONTSIZE', (0,0), (-1,-1), 9), ('LEADING', (0,0), (-1,-1), 13),
        ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 6), ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story += [t, sp(12)]

    story += [
        colored_box('FLUXO COPY 2.0 ENHANCED: Diagnostico de Consciencia → Equacao de Valor → Selecao de Framework → Producao → 10 Regras de QC → Aprovacao', bg=COPY_BG),
        sp(8),
        body('<b>Assinatura metodologica:</b> Esta metodologia e propriedade intelectual da Cative. Integracao com Copy Squad (Cyrus/Halbert/Kennedy/Georgi), Hormozi Squad (Value Equation) e Advisory Board (mental models). Versao 3.0 — Marco 2026.'),
    ]

    doc.build(story)
    print(f'[OK] {OUT}')

if __name__ == '__main__':
    build()
