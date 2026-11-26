# -*- coding: utf-8 -*-
"""Testes do brain.py: cada subcomando num cérebro temporário copiado do template."""

import datetime as dt
import json
import unittest

from apoio import NOTA_OK, CerebroTeste, brain, git, git_init, n_commits


class TestOnde(CerebroTeste):
    def test_por_argumento(self):
        r = self.brain("--json", "onde")
        self.assertEqual(r.returncode, 0, r.stderr)
        dados = json.loads(r.stdout)
        self.assertEqual(dados["origem"], "argumento")
        self.assertEqual(dados["cerebro"], str(self.cerebro))

    def test_por_variavel(self):
        r = self.brain("--json", "onde", com_cerebro=False, env_extra={"SEGUNDO_CEREBRO": str(self.cerebro)})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["origem"], "variavel")

    def test_por_config_na_home(self):
        (self.home / ".segundo-cerebro.json").write_text(json.dumps({"cerebro": str(self.cerebro)}), encoding="utf-8")
        r = self.brain("--json", "onde", com_cerebro=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["origem"], "config")

    def test_subindo_da_pasta_atual(self):
        r = self.brain("--json", "onde", com_cerebro=False, cwd=self.cerebro / "empresa" / "clientes")
        self.assertEqual(r.returncode, 0, r.stderr)
        dados = json.loads(r.stdout)
        self.assertEqual(dados["origem"], "pasta-atual")
        self.assertEqual(dados["cerebro"], str(self.cerebro))

    def test_config_quebrada_da_erro_em_portugues(self):
        (self.home / ".segundo-cerebro.json").write_text("{nao é json", encoding="utf-8")
        r = self.brain("onde", com_cerebro=False, cwd=self.tmp)
        self.assertEqual(r.returncode, 1)
        self.assertIn("não consegui ler", r.stderr)

    def test_sem_cerebro_nenhum(self):
        r = self.rodar_script(brain.Path(brain.__file__), ["onde"], cwd=self.tmp)
        self.assertEqual(r.returncode, 1)
        self.assertIn("não achei o cérebro", r.stderr)

    def test_pasta_que_nao_e_cerebro(self):
        r = self.brain("onde", com_cerebro=False, env_extra={"SEGUNDO_CEREBRO": str(self.tmp)})
        self.assertEqual(r.returncode, 1)
        self.assertIn("não parece um cérebro", r.stderr)


class TestLog(CerebroTeste):
    def test_cria_o_mes_e_acrescenta(self):
        r = self.brain("log", "--assunto", "tabela de preços", "--fiz", "revisei a tabela",
                       "--pendente", "confirmar o frete", "--quando", "2026-11-10 09:30")
        self.assertEqual(r.returncode, 0, r.stderr)
        texto = self.ler("log/2026-11.md")
        self.assertTrue(texto.startswith("---\ntipo: nota\n"))
        self.assertIn("## [2026-11-10 09:30] tabela de preços · entrega\n- fiz: revisei a tabela\n"
                      "- pendente: confirmar o frete\n", texto)
        r = self.brain("log", "--assunto", "outra", "--tipo", "nota", "--fiz", "a", "--fiz", "b",
                       "--quando", "2026-11-11 10:00")
        self.assertEqual(r.returncode, 0, r.stderr)
        texto2 = self.ler("log/2026-11.md")
        self.assertTrue(texto2.startswith(texto), "o arquivo antigo precisa continuar igual no começo")
        self.assertTrue(texto2.endswith("## [2026-11-11 10:00] outra · nota\n- fiz: a\n- fiz: b\n"))
        self.assertEqual(self.codigos(), {})

    def test_simular_nao_grava(self):
        r = self.brain("log", "--assunto", "x", "--fiz", "y", "--simular", "--quando", "2026-11-10 09:30")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Simulado", r.stdout)
        self.assertFalse((self.cerebro / "log" / "2026-11.md").exists())

    def test_entrada_json_pelo_stdin(self):
        dados = {"assunto": "frete", "tipo": "entrega", "fiz": ["texto com `crase` e $cifrão e \"aspas\""],
                 "quando": "2026-11-10 08:00"}
        r = self.brain("--json", "log", "--entrada", "-", entrada=json.dumps(dados))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('- fiz: texto com `crase` e $cifrão e "aspas"', self.ler("log/2026-11.md"))
        self.assertTrue(json.loads(r.stdout)["ok"])

    def test_entrada_json_com_campo_desconhecido(self):
        r = self.brain("log", "--entrada", "-", entrada=json.dumps({"assunto": "a", "fizz": ["b"]}))
        self.assertEqual(r.returncode, 1)
        self.assertIn("desconhecido", r.stderr)

    def test_tipo_invalido(self):
        r = self.brain("log", "--assunto", "x", "--tipo", "festa", "--fiz", "y")
        self.assertEqual(r.returncode, 1)
        self.assertIn("tipo «festa» inválido", r.stderr)

    def test_sem_linhas(self):
        r = self.brain("log", "--assunto", "x")
        self.assertEqual(r.returncode, 1)
        self.assertIn("pelo menos uma linha", r.stderr)

    def test_quebra_de_linha_recusada(self):
        r = self.brain("log", "--assunto", "x", "--fiz", "linha 1\nlinha 2")
        self.assertEqual(r.returncode, 1)
        self.assertIn("quebra de linha", r.stderr)

    def test_segredo_barrado_e_nada_gravado(self):
        r = self.brain("log", "--assunto", "x", "--fiz", "a chave é sk-abcdefghijklmnopqrstuvwx",
                       "--quando", "2026-11-10 09:30")
        self.assertEqual(r.returncode, 1)
        self.assertIn("segredo", r.stderr)
        self.assertFalse((self.cerebro / "log" / "2026-11.md").exists())

    def test_wikilink_quebrado_barrado(self):
        r = self.brain("log", "--assunto", "x", "--fiz", "ver [[nao-existe]]")
        self.assertEqual(r.returncode, 1)
        self.assertIn("[[nao-existe]]", r.stderr)

    def test_wikilink_que_existe_passa(self):
        r = self.brain("log", "--assunto", "x", "--fiz", "atualizei [[empresa]]", "--quando", "2026-11-10 09:30")
        self.assertEqual(r.returncode, 0, r.stderr)


class TestDecisao(CerebroTeste):
    CAMPOS = ["--contexto", "O carrinho caiu 12%.", "--decisao", "Frete grátis acima de 300 reais.",
              "--consequencias", "A margem cai.", "--alternativas", "Cupom: descartado."]

    def test_cria_arquivo_e_entrada(self):
        r = self.brain("decisao", "--titulo", "Frete grátis acima de 300", *self.CAMPOS,
                       "--quando", "2026-11-10 10:00")
        self.assertEqual(r.returncode, 0, r.stderr)
        texto = self.ler("decisoes/2026-11-10-frete-gratis-acima-de-300.md")
        self.assertIn("tipo: decisao", texto)
        self.assertIn("status: ativo", texto)
        for secao in ("## Contexto", "## Decisão", "## Consequências", "## Alternativas"):
            self.assertIn(secao, texto)
        log = self.ler("log/2026-11.md")
        self.assertIn("· decisao\n- decidi: Frete grátis acima de 300 reais. → [[2026-11-10-frete-gratis-acima-de-300]]", log)
        self.assertEqual(self.codigos(), {})

    def test_proposta_ganha_pendente(self):
        r = self.brain("decisao", "--titulo", "Abrir aos sábados", *self.CAMPOS, "--proposta",
                       "--quando", "2026-11-10 10:00")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("status: proposta", self.ler("decisoes/2026-11-10-abrir-aos-sabados.md"))
        self.assertIn("- pendente: aceitar ou vetar a proposta [[2026-11-10-abrir-aos-sabados]]", self.ler("log/2026-11.md"))

    def test_titulo_repetido_recusado(self):
        args = ["decisao", "--titulo", "Mesmo título", *self.CAMPOS, "--quando", "2026-11-10 10:00"]
        self.assertEqual(self.brain(*args).returncode, 0)
        r = self.brain(*args)
        self.assertEqual(r.returncode, 1)
        self.assertIn("já existe", r.stderr)

    def test_substitui(self):
        self.brain("decisao", "--titulo", "Velha", *self.CAMPOS, "--quando", "2026-11-01 10:00")
        r = self.brain("decisao", "--titulo", "Nova", *self.CAMPOS, "--substitui", "[[2026-11-01-velha]]",
                       "--quando", "2026-11-10 10:00")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('substitui: "[[2026-11-01-velha]]"', self.ler("decisoes/2026-11-10-nova.md"))
        self.assertEqual(self.codigos(), {})

    def test_substitui_inexistente(self):
        r = self.brain("decisao", "--titulo", "Nova", *self.CAMPOS, "--substitui", "nao-existe")
        self.assertEqual(r.returncode, 1)
        self.assertIn("não achei decisoes/nao-existe.md", r.stderr)

    def test_secao_faltando(self):
        r = self.brain("decisao", "--titulo", "Sem alternativas", "--contexto", "c", "--decisao", "d",
                       "--consequencias", "e")
        self.assertEqual(r.returncode, 1)
        self.assertIn("--alternativas", r.stderr)
        self.assertEqual(list((self.cerebro / "decisoes").glob("*-sem-alternativas.md")), [])


class TestReferenciaEMemoria(CerebroTeste):
    def test_referencia(self):
        r = self.brain("referencia", "--titulo", "Pesquisa de preços", "--fonte", "https://exemplo.com/a?b=1",
                       "--por-que", "Concorrente cobra 15% menos.", "--resumo", "- preço médio caiu",
                       "--quando", "2026-11-10 11:00")
        self.assertEqual(r.returncode, 0, r.stderr)
        texto = self.ler("referencias/2026-11-10-pesquisa-de-precos.md")
        self.assertIn('fonte: "https://exemplo.com/a?b=1"', texto)
        self.assertIn("## Por que importa\nConcorrente cobra 15% menos.", texto)
        self.assertIn("· ingestao\n- fiz: ingeri Pesquisa de preços → [[2026-11-10-pesquisa-de-precos]]\n"
                      "- fonte: https://exemplo.com/a?b=1", self.ler("log/2026-11.md"))
        self.assertEqual(self.codigos(), {})

    def test_referencia_sem_fonte(self):
        r = self.brain("referencia", "--titulo", "X", "--por-que", "y")
        self.assertEqual(r.returncode, 1)
        self.assertIn("--fonte", r.stderr)

    def test_memoria_cria_e_acrescenta(self):
        r = self.brain("memoria", "--titulo", "Fechamento do caixa", "--texto", "Fecha no dia 25.",
                       "--quando", "2026-11-10 12:00")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("criada", r.stdout)
        r = self.brain("memoria", "--titulo", "Fechamento do caixa", "--texto", "Agora no dia 26.",
                       "--quando", "2026-11-12 12:00")
        self.assertIn("acrescentada", r.stdout)
        texto = self.ler("memoria/fechamento-do-caixa.md")
        self.assertIn("tipo: memoria", texto)
        self.assertIn("## 2026-11-10\nFecha no dia 25.\n", texto)
        self.assertTrue(texto.endswith("## 2026-11-12\nAgora no dia 26.\n"))

    def test_memoria_com_cpf_barrada(self):
        r = self.brain("memoria", "--titulo", "Cliente", "--texto", "CPF 123.456.789-09")
        self.assertEqual(r.returncode, 1)
        self.assertIn("CPF", r.stderr)
        self.assertFalse((self.cerebro / "memoria" / "cliente.md").exists())


class TestMapaEBusca(CerebroTeste):
    def test_mapa_lista_notas_e_detecta_desatualizado(self):
        self.escrever("empresa/clientes/atacado.md", NOTA_OK)
        avisos = self.codigos("aviso")
        self.assertIn("mapa", avisos)
        r = self.brain("mapa")
        self.assertEqual(r.returncode, 0, r.stderr)
        mapa = self.ler("MAPA.md")
        self.assertIn("- [[atacado]] · empresa/clientes · Primeiro parágrafo da nota, que vira a descrição "
                      "no MAPA. Liga para empresa.", mapa)
        self.assertNotIn("mapa", self.codigos("aviso"))

    def test_buscar_ignora_acento_e_caixa(self):
        self.escrever("empresa/produtos/tabela.md", NOTA_OK.replace("Primeiro parágrafo", "Os PREÇOS de 2027"))
        r = self.brain("buscar", "precos", "2027")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("empresa/produtos/tabela.md:9: Os PREÇOS de 2027", r.stdout)

    def test_buscar_nada(self):
        r = self.brain("buscar", "zzzinexistente")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Não achei nada", r.stdout)

    def test_buscar_omite_segredo(self):
        self.escrever("memoria/x.md", NOTA_OK + "\nchave sk-abcdefghijklmnopqrstuvwx do fornecedor\n")
        r = self.brain("buscar", "fornecedor")
        self.assertIn("‹segredo omitido›", r.stdout)
        self.assertNotIn("sk-abcdefghijklmnop", r.stdout)


class TestValidar(CerebroTeste):
    def test_template_limpo(self):
        r = self.brain("validar")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Resumo: 0 erro(s)", r.stdout)

    def test_codigo_de_saida_1_com_erro(self):
        self.escrever("empresa/sem-frontmatter.md", "# Sem frontmatter\n")
        r = self.brain("--json", "validar")
        self.assertEqual(r.returncode, 1)
        dados = json.loads(r.stdout)
        self.assertFalse(dados["ok"])
        self.assertTrue(any(p["codigo"] == "frontmatter" for p in dados["problemas"]))

    def test_frontmatter(self):
        self.escrever("empresa/a.md", "# sem\n")
        self.escrever("empresa/b.md", NOTA_OK.replace("tipo: nota", "tipo: rascunho-livre"))
        self.escrever("empresa/c.md", NOTA_OK.replace("status: ativo", "status: talvez"))
        self.escrever("empresa/d.md", NOTA_OK.replace("created: 2026-11-01", "created: 01/11/2026"))
        self.escrever("empresa/e.md", NOTA_OK.replace("created: 2026-11-01\n", ""))
        self.escrever("empresa/f.md", "---\ntipo: nota\n")
        arquivos = {p.arquivo for p in self.codigos()["frontmatter"]}
        self.assertEqual(arquivos, {"empresa/%s.md" % x for x in "abcdef"})

    def test_readme_e_log_nao_pedem_frontmatter(self):
        self.escrever("empresa/clientes/README.md", "# só texto\n")
        self.assertNotIn("frontmatter", self.codigos())

    def test_wikilink_quebrado_e_codigo_ignorado(self):
        self.escrever("empresa/a.md", NOTA_OK + "\nVer [[fantasma]] e [[empresa|a empresa]] e `[[exemplo]]`.\n"
                      "```\n[[dentro-do-bloco]]\n```\n<!-- [[comentario]] -->\n")
        erros = self.codigos()["wikilink"]
        self.assertEqual([p.mensagem.split("]]")[0] for p in erros], ["[[fantasma"])
        self.assertEqual(erros[0].linha, 11)

    def test_wikilink_com_caminho_e_anexo(self):
        self.escrever("empresa/a.md", NOTA_OK + "\n[[empresa/empresa]] e ![[foto.png]]\n")
        (self.cerebro / "empresa" / "foto.png").write_bytes(b"\x89PNG")
        self.assertNotIn("wikilink", self.codigos())

    def test_log_formato(self):
        self.escrever("log/2026-11.md",
                      "# Log\n\n"
                      "## [2026-11-10 10:00] ok · entrega\n- fiz: algo\n\n"
                      "## 2026-11-10 sem colchete\n- fiz: x\n\n"
                      "## [2026-11-10 10:00] tipo ruim · festa\n- fiz: x\n\n"
                      "## [2026-10-31 10:00] mes errado · nota\n- fiz: x\n\n"
                      "## [2026-11-10 10:00] rotulo ruim · nota\n- talvez: x\n\n"
                      "## [2026-11-10 10:00] vazia · nota\n\n")
        linhas = sorted(p.linha for p in self.codigos()["log"])
        self.assertEqual(linhas, [6, 9, 12, 16, 18])

    def test_log_nome_fora_do_padrao(self):
        self.escrever("log/novembro.md", "x\n")
        self.assertIn("log", self.codigos())

    def test_so_acrescimo_com_git(self):
        self.com_git()
        self.brain("log", "--assunto", "a", "--fiz", "primeira", "--quando", "2026-11-10 09:00")
        git(self.cerebro, "add", "-A")
        git(self.cerebro, "commit", "-q", "-m", "log")
        # acrescentar no fim: ok
        self.brain("log", "--assunto", "b", "--fiz", "segunda", "--quando", "2026-11-10 10:00")
        self.assertNotIn("so-acrescimo", self.codigos())
        # editar linha antiga: erro
        caminho = self.cerebro / "log" / "2026-11.md"
        texto = caminho.read_text(encoding="utf-8").replace("- fiz: primeira", "- fiz: primeira (editada)")
        caminho.write_text(texto, encoding="utf-8")
        erros = self.codigos()["so-acrescimo"]
        self.assertEqual(len(erros), 1)
        self.assertIn("primeira", erros[0].mensagem)
        # apagar o arquivo: erro
        caminho.unlink()
        self.assertIn("apagado", self.codigos()["so-acrescimo"][0].mensagem)

    def test_so_acrescimo_com_cerebro_em_subpasta_do_repo(self):
        # caso do exemplo/ dentro do kit: o repo git é a pasta de cima
        git_init(self.tmp)
        self.brain("log", "--assunto", "a", "--fiz", "primeira", "--quando", "2026-11-10 09:00")
        git(self.tmp, "add", "cerebro")
        git(self.tmp, "commit", "-q", "-m", "inicial")
        self.assertNotIn("so-acrescimo", self.codigos())
        caminho = self.cerebro / "log" / "2026-11.md"
        caminho.write_text(caminho.read_text(encoding="utf-8").replace("primeira", "outra"), encoding="utf-8")
        self.assertEqual([p.arquivo for p in self.codigos()["so-acrescimo"]], ["log/2026-11.md"])

    def test_so_acrescimo_tolera_crlf(self):
        self.com_git()
        self.brain("log", "--assunto", "a", "--fiz", "x", "--quando", "2026-11-10 09:00")
        git(self.cerebro, "add", "-A")
        git(self.cerebro, "commit", "-q", "-m", "log")
        caminho = self.cerebro / "log" / "2026-11.md"
        caminho.write_bytes(caminho.read_bytes().replace(b"\n", b"\r\n"))
        self.assertNotIn("so-acrescimo", self.codigos())

    def test_decisao_sem_secao_e_nome_errado(self):
        self.escrever("decisoes/2026-11-10-x.md",
                      "---\ntipo: decisao\ncreated: 2026-11-10\nstatus: ativo\n---\n\n# X\n\n## Contexto\nc\n\n## Decisão\n\n")
        self.escrever("decisoes/sem-data.md", NOTA_OK.replace("tipo: nota", "tipo: decisao"))
        msgs = [p.mensagem for p in self.codigos()["decisao"]]
        self.assertTrue(any("Consequências" in m for m in msgs))
        self.assertTrue(any("Alternativas" in m for m in msgs))
        self.assertTrue(any("está vazia" in m for m in msgs))
        self.assertTrue(any("padrão de nome" in m for m in msgs))

    def test_decisao_commitada_nao_se_edita_mas_status_pode(self):
        self.brain("decisao", "--titulo", "Teste", "--contexto", "c", "--decisao", "d", "--consequencias", "e",
                   "--alternativas", "f", "--proposta", "--quando", "2026-11-10 10:00")
        self.com_git()
        rel = "decisoes/2026-11-10-teste.md"
        original = self.ler(rel)
        self.escrever(rel, original.replace("status: proposta", "status: ativo"))
        self.assertNotIn("decisao-editada", self.codigos())
        self.escrever(rel, original.replace("\nd\n", "\nd mudada\n"))
        self.assertIn("decisao-editada", self.codigos())

    def test_referencia_sem_fonte_nem_por_que(self):
        self.escrever("referencias/2026-11-10-x.md", NOTA_OK.replace("tipo: nota", "tipo: referencia"))
        msgs = [p.mensagem for p in self.codigos()["referencia"]]
        self.assertTrue(any("fonte" in m for m in msgs))
        self.assertTrue(any("Por que importa" in m for m in msgs))

    def test_cada_tipo_de_segredo(self):
        amostras = [
            "sk-proj-abcdefghijklmnopqrstu", "ghp_abcdefghijklmnopqrstuvwxyz0123",
            "AKIAABCDEFGHIJKLMNOP", "eyJhbGciOiJIUzI1.eyJzdWIiOiIxMjM0.SflKxwRJSMeKKF2QT4",
            "xoxb-1234567890-abcdef", "senha: hunter2", "password=hunter2", "123.456.789-09",
        ]
        for i, amostra in enumerate(amostras):
            self.escrever("memoria/s%d.md" % i, NOTA_OK + "\n%s\n" % amostra)
        arquivos = {p.arquivo for p in self.codigos()["segredo"]}
        self.assertEqual(arquivos, {"memoria/s%d.md" % i for i in range(len(amostras))})

    def test_texto_comum_nao_e_segredo(self):
        self.escrever("memoria/ok.md", NOTA_OK + "\nNunca escreva a senha aqui. task-force e desk-top.\n")
        self.assertNotIn("segredo", self.codigos())

    def test_eu_md_acima_de_80_linhas(self):
        self.escrever("eu.md", self.ler("eu.md") + "- linha\n" * 60)
        self.assertIn("tamanho", self.codigos())

    def test_claude_md_sem_import(self):
        self.escrever("CLAUDE.md", self.ler("CLAUDE.md").replace("@eu.md\n", ""))
        self.assertIn("estrutura", self.codigos())

    def test_estrutura_faltando(self):
        (self.cerebro / "log" / "README.md").unlink()
        (self.cerebro / "log").rmdir()
        self.assertIn("estrutura", self.codigos())

    def test_orfa_e_proposta_velha(self):
        velha = (dt.date.today() - dt.timedelta(days=30)).isoformat()
        self.escrever("empresa/solta.md", NOTA_OK.replace("status: ativo", "status: proposta")
                      .replace("created: 2026-11-01", "created: " + velha))
        avisos = self.codigos("aviso")
        self.assertEqual([p.arquivo for p in avisos["orfa"]], ["empresa/solta.md"])
        self.assertEqual([p.arquivo for p in avisos["proposta-velha"]], ["empresa/solta.md"])

    def test_projeto_sem_proxima_acao_e_parado(self):
        modelo = "---\ntipo: projeto\ncreated: 2026-11-01\nstatus: %s\n%s---\n\n# P\n\nLiga [[empresa]].\n"
        velho = (dt.date.today() - dt.timedelta(days=20)).isoformat()
        recente = dt.date.today().isoformat()
        self.escrever("empresa/projetos/sem-proxima.md", modelo % ("ativo", ""))
        self.escrever("empresa/projetos/parado.md", modelo % ("ativo", "proxima_acao: ligar\nrevisado: %s\n" % velho))
        self.escrever("empresa/projetos/em-dia.md", modelo % ("ativo", "proxima_acao: ligar\nrevisado: %s\n" % recente))
        self.escrever("empresa/projetos/arquivado.md", modelo % ("arquivado", ""))
        avisos = self.codigos("aviso")
        self.assertEqual([p.arquivo for p in avisos["projeto-sem-proxima"]], ["empresa/projetos/sem-proxima.md"])
        self.assertEqual([p.arquivo for p in avisos["projeto-parado"]], ["empresa/projetos/parado.md"])
        self.assertNotIn("frontmatter", self.codigos())  # os campos são aceitos, não exigidos

    def test_projeto_revisado_com_data_invalida_e_erro(self):
        self.escrever("empresa/projetos/x.md", "---\ntipo: projeto\ncreated: 2026-11-01\nstatus: ativo\n"
                      "proxima_acao: ligar\nrevisado: ontem\n---\n\n# X\n")
        self.assertIn("frontmatter", self.codigos())

    def test_nome_repetido(self):
        self.escrever("empresa/clientes/igual.md", NOTA_OK)
        self.escrever("empresa/produtos/igual.md", NOTA_OK)
        self.assertIn("nome-repetido", self.codigos("aviso"))

    def test_tipos_de_marketing_aceitos(self):
        # marca, persona e formato: o módulo opcional de marketing (prompts/08)
        for tipo in ("marca", "persona", "formato"):
            self.escrever("empresa/marketing/%s-x.md" % tipo, NOTA_OK.replace("tipo: nota", "tipo: " + tipo))
        self.assertNotIn("frontmatter", self.codigos())

    def test_repo_dentro_do_cerebro_e_erro(self):
        repo = self.cerebro / "empresa" / "projetos" / "site-da-loja"
        (repo / ".git").mkdir(parents=True)
        (repo / "README.md").write_text("# código, sem frontmatter\n", encoding="utf-8")
        erros = self.codigos()
        self.assertEqual([p.arquivo for p in erros["repo-dentro"]], ["empresa/projetos/site-da-loja/"])
        self.assertIn("../Projetos/", erros["repo-dentro"][0].mensagem)
        # o conteúdo do repo não é lido como nota: um erro só, não um por arquivo
        self.assertNotIn("frontmatter", erros)

    def test_repo_com_git_em_arquivo_tambem(self):
        # worktree e submódulo têm .git como arquivo, não pasta
        repo = self.cerebro / "empresa" / "outro-repo"
        repo.mkdir(parents=True)
        (repo / ".git").write_text("gitdir: /em/outro/lugar\n", encoding="utf-8")
        self.assertIn("repo-dentro", self.codigos())

    def test_arquivo_pesado_e_aviso(self):
        with open(self.cerebro / "empresa" / "video.mp4", "wb") as f:
            f.truncate(brain.LIMITE_PESADO_MB * 1024 * 1024 + 1)
        (self.cerebro / "empresa" / "leve.png").write_bytes(b"\x89PNG")
        avisos = self.codigos("aviso")
        self.assertEqual([p.arquivo for p in avisos["arquivo-pesado"]], ["empresa/video.mp4"])
        self.assertNotIn("arquivo-pesado", self.codigos("erro"))

    def test_rapido_so_olha_o_que_mudou(self):
        self.escrever("empresa/quebrada.md", "# sem frontmatter\n")
        self.com_git()
        self.assertIn("frontmatter", self.codigos())
        rapido = [p for p in brain.validar(self.cerebro, rapido=True) if p.nivel == "erro"]
        self.assertEqual(rapido, [])
        self.escrever("empresa/nova.md", "# outra sem frontmatter\n")
        rapido = [p.arquivo for p in brain.validar(self.cerebro, rapido=True) if p.nivel == "erro"]
        self.assertEqual(rapido, ["empresa/nova.md"])


class TestCommit(CerebroTeste):
    def test_so_pastas_do_cerebro(self):
        self.com_git()
        self.escrever("rascunho-solto.txt", "fora das pastas do cérebro\n")
        self.brain("log", "--assunto", "a", "--fiz", "b", "--quando", "2026-11-10 09:00")
        r = self.brain("--json", "commit")
        self.assertEqual(r.returncode, 0, r.stderr)
        dados = json.loads(r.stdout)
        self.assertEqual(dados["arquivos"], ["log/2026-11.md"])
        self.assertEqual(n_commits(self.cerebro), 2)
        status = git(self.cerebro, "status", "--porcelain").stdout
        self.assertIn("?? rascunho-solto.txt", status)

    def test_guia_de_bolso_entra_no_commit(self):
        self.com_git()
        self.escrever("COMECE-AQUI.md", self.ler("COMECE-AQUI.md") + "\n- linha nova\n")
        r = self.brain("--json", "commit")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("COMECE-AQUI.md", json.loads(r.stdout)["arquivos"])

    def test_nada_para_commitar(self):
        self.com_git()
        r = self.brain("commit")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Nada para commitar", r.stdout)

    def test_recusa_com_erro_de_validacao(self):
        self.com_git()
        self.escrever("empresa/quebrada.md", "# sem frontmatter\n")
        r = self.brain("commit")
        self.assertEqual(r.returncode, 1)
        self.assertIn("nada foi commitado", r.stderr)
        self.assertEqual(n_commits(self.cerebro), 1)

    def test_recusa_staged_fora_das_pastas(self):
        self.com_git()
        self.escrever("fora.txt", "x\n")
        git(self.cerebro, "add", "fora.txt")
        r = self.brain("commit")
        self.assertEqual(r.returncode, 1)
        self.assertIn("fora das pastas do cérebro", r.stderr)

    def test_sem_git(self):
        r = self.brain("commit")
        self.assertEqual(r.returncode, 1)
        self.assertIn("não é um repositório git", r.stderr)

    def test_push_sem_remoto_avisa(self):
        self.com_git()
        self.brain("log", "--assunto", "a", "--fiz", "b", "--quando", "2026-11-10 09:00")
        r = self.brain("commit", "--push")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("sem remoto", r.stdout)


class TestUtilidades(unittest.TestCase):
    def test_slugificar(self):
        self.assertEqual(brain.slugificar("Preço é Ação! 2027"), "preco-e-acao-2027")

    def test_yaml_valor_ida_e_volta(self):
        for valor in ("simples", "com: dois pontos", 'aspas "dentro"', "#hashtag", "https://a.b/c?d=1"):
            campos, _, _, _ = brain.separar_frontmatter("---\nx: %s\n---\n" % brain.yaml_valor(valor))
            self.assertEqual(campos["x"], valor)


if __name__ == "__main__":
    unittest.main()
