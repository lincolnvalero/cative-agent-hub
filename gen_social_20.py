#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera social_2_0_enhanced.pdf"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from gen_utils import *

OUT = os.path.join(os.path.dirname(__file__), 'social_2_0_enhanced.pdf')

def build():
    doc = make_doc(OUT, 'Social 2.0 Enhanced — Cative')
    story = []

    cover_page(story,
        title='Social 2.0 Enhanced',
        subtitle='Metodologia de Social Media Estrategico e Scheduling',
        version='Versao 3.0  |  Marco 2026',
        badge='Cative Original  +  Brand Squad  +  Storytelling Squad  +  Traffic Masters  +  Movement Squad',
        bg=SOC_BG, acc=SOC_ACC)

    # POR QUE EVOLUIR
    story += [
        h1('POR QUE EVOLUIR O SOCIAL 2.0', bg=SOC_BG),
        body('O Social 2.0 original ja definia pilares de conteudo, arquetipos de marca e specs por plataforma. A versao Enhanced adiciona inteligencia de narrativa, disponibilidade mental (Byron Sharp) e arquitetura de movimento — transformando o social de "presenca" para "sistema de aquisicao de audiencia".'),
        sp(8),
        two_col(
            'O QUE JA TINHAMOS', [
                '12 arquetipos de marca (Jung)',
                '7 pilares de conteudo com % recomendados',
                'Specs por plataforma (posts/semana, hashtags, formatos)',
                'Orientacoes de Stories e Reels',
                'Sugestao de 8-12 posts por sprint',
            ],
            'O QUE ADICIONAMOS', [
                'Byron Sharp: Disponibilidade Mental + Ativos Distintivos',
                'Kapferer Identity Prism para consistencia de conteudo',
                'Dan Harmon Story Circle para series de conteudo',
                'Hero Journey para narrativa de marca no feed',
                'Traffic Masters: benchmarks + sinais de fadiga criativa',
                'Movement Squad: conteudo de manifesto e identidade coletiva',
                'Templates de formatos por objetivo e plataforma',
                'Sistema de Calendario Editorial 30 dias',
            ],
            l_bg=colors.HexColor('#f3e5ff'), r_bg=colors.HexColor('#e8f8f5')
        ),
        pb(),
    ]

    # SECAO 1 — FUNDACAO DE MARCA
    story += [
        h1('SECAO 1  —  FUNDACAO DA MARCA (ANTES DE PLANEJAR QUALQUER POST)', bg=SOC_BG),
        body('<b>Nenhum calendario editorial deve ser montado antes desta secao estar respondida.</b> Conteudo sem fundacao de marca e ruido — aumenta impressoes, nao constroi negocio.'),
        sp(8),
    ]

    story += [h2('1A. Arquetipo de Marca (Base Jung)', SOC_BG), sp(4)]
    arq_data = [
        [Paragraph(h, S['th']) for h in ['ARQUETIPO', 'DESEJO CENTRAL', 'TOM DE VOZ', 'TIPO DE CONTEUDO QUE ATRAI']],
        ['Heroi', 'Dominio e conquista', 'Desafiador, inspiracional', 'Resultados, superacao, "antes e depois"'],
        ['Cuidador', 'Servir e proteger', 'Acolhedor, empatico, seguro', 'Dicas praticas, cuidado, comunidade'],
        ['Amante', 'Intimidade e conexao', 'Sensorial, emocional, exclusivo', 'Estetica, experiencia, bastidores premium'],
        ['Mago', 'Transformacao', 'Misterioso, visionario, poderoso', 'Revelacoes, metodologias, "o segredo"'],
        ['Sabio', 'Entendimento e verdade', 'Educativo, analitico, preciso', 'Dados, estudos, explicacoes profundas'],
        ['Inocente', 'Felicidade e pureza', 'Otimista, simples, genuino', 'Cotidiano, alegria, valores simples'],
        ['Explorador', 'Liberdade e descoberta', 'Aventureiro, curioso, anti-convencao', 'Novidades, bastidores, experimentos'],
        ['Criador', 'Inovar e deixar legado', 'Expressivo, visionary, artistico', 'Processo criativo, design, craftsmanship'],
        ['Governante', 'Controle e ordem', 'Autoritativo, premium, estruturado', 'Lideranca, padrao, benchmark do setor'],
        ['Colega', 'Pertencimento', 'Igualitario, inclusivo, informal', 'Comunidade, humor, conteudo colaborativo'],
        ['Bobo', 'Leveza e diversao', 'Humoristico, irreverente, surpreendente', 'Memes, entretenimento, criatividade leve'],
        ['Sagrado', 'Conexao espiritual', 'Profundo, simbolico, transformador', 'Proposito, legado, impacto'],
    ]
    for i, row in enumerate(arq_data):
        if i > 0:
            arq_data[i] = [Paragraph(str(c), S['tdc'] if j==0 else S['td']) for j, c in enumerate(row)]
        else:
            arq_data[i] = [Paragraph(str(c), S['th']) for c in row]
    t = Table(arq_data, colWidths=[2.5*cm, 3.2*cm, 3.5*cm, 7.5*cm], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SOC_BG),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5), ('LEADING', (0,0), (-1,-1), 12),
        ('TOPPADDING', (0,0), (-1,-1), 5), ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 5), ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story += [t, sp(10)]

    story += [
        h2('1B. Identity Prism de Kapferer (Novo)', SOC_BG), sp(4),
        body('Use o Identity Prism para garantir que cada post publicado esteja alinhado com todas as 6 facetas da identidade da marca:'),
        sp(6),
    ]
    prism_data = [
        [Paragraph(h, S['th']) for h in ['FACETA', 'PERGUNTA-CHAVE', 'APLICACAO NO SOCIAL']],
        ['Physique (Fisica)', 'Como a marca parece fisicamente?', 'Visual identity: cores, fontes, estilo fotografico, grid'],
        ['Personalidade', 'Se fosse uma pessoa, quem seria?', 'Tom de voz, linguagem, emojis, formalidade'],
        ['Cultura', 'Quais valores e crencas definem a marca?', 'Conteudo de posicionamento, manifesto, temas de valor'],
        ['Relacao', 'Que tipo de relacao tem com o cliente?', 'Como responde comentarios, tom de DMs, engajamento'],
        ['Reflexo (Externo)', 'Como o cliente quer ser visto ao usar a marca?', 'Status, identidade aspiracional que o conteudo projeta'],
        ['Auto-Imagem (Interno)', 'Como o cliente se sente ao usar?', 'Conteudo emocional, "voce e o tipo de pessoa que..."'],
    ]
    for i, row in enumerate(prism_data):
        if i > 0:
            prism_data[i] = [Paragraph(str(c), S['tdb'] if j==0 else S['td']) for j, c in enumerate(row)]
        else:
            prism_data[i] = [Paragraph(str(c), S['th']) for c in row]
    t = Table(prism_data, colWidths=[3.2*cm, 5*cm, 8.5*cm], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SOC_BG),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, colors.HexColor('#f3e5ff')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('FONTSIZE', (0,0), (-1,-1), 9), ('LEADING', (0,0), (-1,-1), 13),
        ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 6), ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story += [t, sp(10)]

    story += [
        h2('1C. Ativos Distintivos de Marca — Byron Sharp (Novo)', SOC_BG), sp(4),
        body('<b>Principio-chave de Sharp:</b> Diferenciacao nao vende. Distintividade constroi. Marcas crescem por disponibilidade mental — ser a primeira a vir a mente na hora da compra. O social deve reforcar ativos visuais e verbais especificos repetidamente.'),
        sp(6),
        info_box('ATIVOS DISTINTIVOS A DEFINIR ANTES DO CALENDARIO', [
            'Cor(es) propria(s): qual cor so sua marca usa de forma consistente?',
            'Personagem ou mascote: existe uma face humana associada a marca?',
            'Tagline ou frase assinatura: repeticao gera familiaridade',
            'Estilo fotografico unico: filtro, enquadramento, tema consistente',
            'Som / Jingle (se aplicavel a video): 3 segundos de audio reconhecivel',
            'Formato de post signature: carrossel com bordas unicas, moldura propria',
        ], bg=colors.HexColor('#f3e5ff'), title_bg=SOC_BG),
        qt('As pessoas nao compram da marca mais diferente. Compram da marca mais lembrada no momento da decisao. — Byron Sharp'),
        pb(),
    ]

    # SECAO 2 — PILARES + NARRATIVA
    story += [
        h1('SECAO 2  —  PILARES DE CONTEUDO EXPANDIDOS COM NARRATIVA', bg=SOC_BG),
        body('Os 7 pilares originais do Cative Social 2.0 sao mantidos e expandidos com templates narrativos baseados em Dan Harmon (Story Circle) e Joseph Campbell (Hero Journey).'),
        sp(8),
    ]

    pilares = [
        ('EDUCATIVO', '30-40%', SOC_ACC,
         'Awareness + Engajamento', 'Dan Harmon Story Circle — ensine atraves de uma pequena jornada de problema-solucao',
         ['Hook: "O erro que 90% comete ao..."', 'Desenvolvimento: o que a maioria acredita vs. a verdade',
          'Virada: o insight ou dado surpreendente', 'CTA: "Salve para nao esquecer" ou comentario']),
        ('INSPIRACIONAL', '15-20%', GREEN,
         'Engajamento + Retencao', 'Hero Journey — o cliente como heroi, a marca como guia',
         ['Apresente um cliente real ou persona que enfrentou o desafio', 'Mostre o momento de virada com a solucao da marca',
          'Termine com o estado de conquista — aspiracional', 'CTA: compartilhamento ou tag de amigo']),
        ('PROMOCIONAL', '10-15%', RED,
         'Conversao', 'Hook-Story-Offer — interrupcao, prova rapida, chamada direta',
         ['Hook: beneficio central em 1 linha (nao nome do produto)', 'Prova: numero, depoimento ou resultado em 2-3 linhas',
          'Oferta: o que inclui + o que resolve', 'CTA: link na bio, direct, ou swipe up']),
        ('BASTIDORES', '10-15%', GOLD,
         'Engajamento + Comunidade', 'Story real — mostrar o processo aumenta confianca',
         ['Mostre o processo de producao, atendimento ou criacao', 'Use linguagem conversacional, nao corporativa',
          'Permita imperfeicoes — autenticidade > polimento excessivo', 'CTA: curiosidade ou pergunta ao publico']),
        ('PROVA SOCIAL', '10-15%', TEAL,
         'Consideracao + Confianca', 'Relato de transformacao — antes/processo/depois',
         ['Formato: citar o cliente + o problema que tinha + o resultado especifico', 'Video depoimento > texto > screenshot',
          'Inclua numero ou prazo real ("em 3 semanas", "R$X de economia")', 'CTA: "Quer o mesmo resultado? Link na bio"']),
        ('ENTRETENIMENTO', '5-10%', PURPLE,
         'Awareness + Viral', 'Padrao de surpresa — violar expectativas de forma positiva',
         ['Meme relevante ao nicho (nao genericos)', 'Opiniao polêmica mas defensavel sobre o setor',
          'Curiosidade surpreendente sobre o tema', 'CTA: compartilhamento, "Marque alguem que..."']),
        ('INSTITUCIONAL', '5-10%', BLUE,
         'Branding + Confianca', 'Manifesto de marca — declaracao de valores e posicionamento',
         ['Use raramente — nao mais que 1x/semana', 'Foque em valores e missao, nao em premios',
          'Conecte a proposito maior que o produto', 'CTA: seguir ou visitar perfil']),
    ]

    for nome, pct, cor, obj, template, tips in pilares:
        header = [[Paragraph(f'{nome}   {pct}', ParagraphStyle('ph', fontName='Helvetica-Bold',
            fontSize=10, textColor=WHITE, leading=14)),
            Paragraph(f'Objetivo: {obj}', ParagraphStyle('po', fontName='Helvetica',
            fontSize=9, textColor=GOLD, leading=14, alignment=TA_RIGHT))]]
        th = Table(header, colWidths=[CW*0.6, CW*0.4])
        th.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), cor),
            ('TOPPADDING', (0,0), (-1,-1), 7), ('BOTTOMPADDING', (0,0), (-1,-1), 7),
            ('LEFTPADDING', (0,0), (-1,-1), 12), ('RIGHTPADDING', (0,0), (-1,-1), 12),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        body_rows = [
            [Paragraph(f'<b>Template narrativo:</b> {template}', S['bullet'])],
        ] + [[Paragraph(f'• {t}', S['bullet'])] for t in tips]
        tb = Table(body_rows, colWidths=[CW])
        tb.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), LIGHT),
            ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 12), ('RIGHTPADDING', (0,0), (-1,-1), 12),
        ]))
        story += [KeepTogether([th, tb, sp(6)])]

    story.append(pb())

    # SECAO 3 — PLATAFORMAS COM BENCHMARKS
    story += [
        h1('SECAO 3  —  PLATAFORMAS COM INTELIGENCIA DE PERFORMANCE', bg=SOC_BG),
        body('Dados de benchmark do Traffic Masters Squad integrados. Use estas referencias para definir metas de performance e identificar sinais de fadiga criativa.'),
        sp(8),
    ]

    plat_data = [
        [Paragraph(h, S['th']) for h in ['PLATAFORMA', 'POSTS/SEM', 'FORMATOS PRIORITARIOS', 'CTR MEDIO', 'CPM MEDIO', 'SINAL DE FADIGA', 'HASHTAGS']],
        ['Instagram', '4-5', 'Reels > Carrossel > Stories > Feed', '0.9-1.5%', 'R$15-45', 'CTR cai, alcance organico cai 40%', '10-20'],
        ['Facebook', '3-4', 'Video > Feed > Stories', '0.7-1.2%', 'R$12-35', 'Frequencia > 3.0 em publico frio', '5-10'],
        ['LinkedIn', '2-3', 'Artigo > Carrossel PDF > Feed texto', '0.3-0.8%', 'R$60-180', 'Engajamento cai apos 5 dias sem post', '3-5'],
        ['TikTok', '5-7', 'Video 15-60s > Dueto > Lives', '1.5-3.0%', 'R$8-25', 'Taxa de conclusao < 30% do video', '5-8'],
        ['YouTube', '1-2', 'Video > Shorts', '0.1-0.4% (ads)', 'R$10-30 (CPV)', 'Watch time < 40% da duracao total', '5-10'],
        ['Pinterest', '5-10', 'Pin estatico > Idea Pin > Video Pin', 'Long tail, SEO visual', 'R$5-18', 'Impressoes caindo em 2 semanas', '5-15'],
    ]
    for i, row in enumerate(plat_data):
        if i > 0:
            plat_data[i] = [Paragraph(str(c), S['tdb'] if j==0 else S['td']) for j, c in enumerate(row)]
    t = Table(plat_data, colWidths=[2.3*cm, 1.6*cm, 4.5*cm, 1.8*cm, 2*cm, 3.5*cm, 1.5*cm], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SOC_BG),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5), ('LEADING', (0,0), (-1,-1), 12),
        ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 5), ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story += [t, sp(10)]

    story += [
        h2('Frequencia e Rotacao de Criativos — Regras Traffic Masters', SOC_BG),
        bul('Prospeccao organica: maximo 3 posts com o mesmo tema/formato sem variar — troque o angulo'),
        bul('Retargeting: conteudo de prova social deve aparecer com frequencia maxima de 3x por semana para o mesmo seguidor'),
        bul('Sinal de troca: se o alcance organico cai mais de 30% em 5 dias, varie o formato (video no lugar de estatico, etc.)'),
        bul('Regra dos ativos distintivos: toda semana, pelo menos 1 post deve reforcar o ativo visual principal da marca'),
        bul('Dark posts para teste: teste 2 versoes de copy do mesmo conteudo via impulsionamento antes de escalar organicamente'),
        pb(),
    ]

    # SECAO 4 — CALENDARIO + MOVIMENTO
    story += [
        h1('SECAO 4  —  CALENDARIO EDITORIAL 30 DIAS + CONTEUDO DE MOVIMENTO', bg=SOC_BG),
        h2('Sistema de Calendario Editorial', SOC_BG),
        body('O calendario deve ser montado por SEMANA com distribuicao de pilares e alternancia de formatos. Use a regra 4-1-1: para cada 6 posts, 4 educativos/entretenimento, 1 inspiracional, 1 promocional.'),
        sp(8),
    ]

    cal_data = [
        [Paragraph(h, S['th']) for h in ['SEMANA', 'SEG', 'TER', 'QUA', 'QUI', 'SEX', 'SAB/DOM']],
        ['Sem 1', 'Educativo\n(Carrossel)', 'Bastidores\n(Stories/Reels)', 'Prova Social\n(Video)', 'Educativo\n(Feed)', 'Promocional\n(Feed+Story)', 'Descanso ou\nEntretenimento'],
        ['Sem 2', 'Inspiracional\n(Reels)', 'Educativo\n(Carrossel)', 'Institucional\n(Feed)', 'Bastidores\n(Stories)', 'Educativo\n(Feed)', 'Prova Social\n(Carrossel)'],
        ['Sem 3', 'Entretenimento\n(Reels)', 'Educativo\n(Feed)', 'Prova Social\n(Video)', 'Educativo\n(Carrossel)', 'Promocional\n(Feed+Story)', 'Inspiracional\n(Feed)'],
        ['Sem 4', 'Educativo\n(Carrossel)', 'Bastidores\n(Reels)', 'Educativo\n(Feed)', 'Institucional\n(Feed)', 'Educativo\n(Carrossel)', 'Promocional\n(Stories)'],
    ]
    for i, row in enumerate(cal_data):
        if i > 0:
            cal_data[i] = [Paragraph(str(c), S['tdb'] if j==0 else S['tdc']) for j, c in enumerate(row)]
    t = Table(cal_data, colWidths=[1.5*cm, 2.7*cm, 2.7*cm, 2.7*cm, 2.7*cm, 2.7*cm, 2.7*cm], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SOC_BG),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5), ('LEADING', (0,0), (-1,-1), 12),
        ('TOPPADDING', (0,0), (-1,-1), 7), ('BOTTOMPADDING', (0,0), (-1,-1), 7),
        ('LEFTPADDING', (0,0), (-1,-1), 5), ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('BACKGROUND', (5,1), (5,-1), colors.HexColor('#fef9e7')),
    ]))
    story += [t, sp(10)]

    story += [
        h2('Conteudo de Movimento — Movement Squad (Novo)', SOC_BG),
        body('Marcas que constroem movimentos reteem audiencia 3x mais do que as que apenas publicam conteudo. Um movimento tem: Identidade compartilhada, Inimigo comum, Manifesto e Rituais de pertencimento.'),
        sp(6),
        info_box('COMO INCORPORAR CONTEUDO DE MOVIMENTO AO CALENDARIO', [
            'MANIFESTO (1x/mes): Post declarando a crenca central da marca — o "porque" do negocio. Nao e sobre o produto, e sobre o mundo que a marca quer construir.',
            'IDENTIDADE COLETIVA (2x/mes): "Se voce e o tipo de pessoa que [valor], esse perfil e para voce." — Cria pertencimento sem excluir.',
            'INIMIGO COMUM (1x/mes): O que sua audiencia ODEIA que o mercado faz errado? A marca toma partido. Ex: "Chega de [problema do setor]".',
            'RITUAL DE PERTENCIMENTO (1x/mes): Desafio, termo proprio da comunidade, formato signature que so seus seguidores conhecem.',
        ], bg=colors.HexColor('#f3e5ff'), title_bg=SOC_BG),
        sp(8),
        colored_box('FLUXO SOCIAL 2.0 ENHANCED: Fundacao de Marca → Pilares com Narrativa → Calendario 30 dias → Publicacao com Ativos Distintivos → Metricas → Ajuste de Frequencia', bg=SOC_BG),
        sp(8),
        body('<b>Assinatura metodologica:</b> Social 2.0 Enhanced — Cative Intelligence Hub. Integracao com Brand Squad (Aaker/Kapferer/Sharp), Storytelling Squad (Campbell/Harmon/Snyder), Traffic Masters (benchmarks), Movement Squad. Versao 3.0 — Marco 2026.'),
    ]

    doc.build(story)
    print(f'[OK] {OUT}')

if __name__ == '__main__':
    build()
