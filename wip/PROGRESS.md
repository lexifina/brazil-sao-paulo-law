# brazil-sao-paulo-law (gitlaw-scraper-dell, 2026-10-30)

Private. Source: ALESP (www.al.sp.gov.br; API baleg-api-prd.al.sp.gov.br). Gate: pass (robots no AI rule, no challenge).

- fetch.py: Constituição (norma 155101) + the Leis Complementares "sem revogação expressa" (API idsTipo=2&idsSituacao=1,
  1,173 normas): per norma the API record, texto original and texto com alterações. One process, 1 s apart. PIDs in my-pids.txt.
- parse.py --only lc --today 2026-10-30 writes 20-lc-NN parts (50 acts, oldest first) only once every act in the part is
  fetched; the fetch runs newest first, so parts appear from 24 downwards.
- Verify a new part: `python -X utf8 check_letters.py corpus.d/20-lc-NN.json` (0 mismatches), build + check.py clean, then
  write corpus.d/20-lc-NN.PUBLISH. Autopush (autopush_dell.py) publishes it.
- Rule: unaltered act = texto original as enacted (dated by DOE publication); altered act = text in force only, credited to
  ALESP, dated by the latest date its notes / ADI record cite. lc-2015-1272 has a 2027-01-01 date (goes to `futuro`).
- 2026-10-30 12:35: all 24 LC parts + Constituição PUBLISHed (1,173 normas listed, 1,172 LCs built; check.py 1,173
  versions clean); main 70c9acf (verified rebuild, older history merged in under the standing yes). Four 1978-1985
  LibreOffice/ABBYY pages write <BODY> in capitals: parse.py and check_letters.py find <body case-insensitively now
  (no published act changed). README "Partial" note now says the LCs are complete and ordinary Leis are coming.
- Ordinary Leis: fetch.py --types 9 running since 12:36 (PID 20244, this session, BelowNormal, 1 s, newest first;
  log fetch-leis.log). parse.py has no Lei parts yet: add a 30-lei-NN loop like the LC one (same rules) once parts fill.
- Next: Emendas Constitucionais, and real history from the struck-through wordings (each annotated with its amending
  act and date).
- 13:31: Lei parts 30-lei-405..413 (newest 442 Leis) PUBLISHed after a full build (check.py 1,615 clean, audit []). Re-run `parse.py --only lei --today ...` as the fetch fills; each new part needs check_letters + full build/check + audit before its .PUBLISH. Each rebuild now takes ~10 min (1,600+ acts) and grows.
- 2026-10-30/31 batches (verify_parts_local.py: build + check.py + audit_push on all parts, then every PUBLISH at once):
  parts 364-404 (3,641 acts clean) -> main c4a1772 (23:51); parts 191-363 (12,267 acts clean) -> main 3cda5b7 (00:34).
  parse.py now skips parts that already have .PUBLISH (a later --today never rewrites them) and leaves out the PDF-only
  Leis (e.g. Lei 16.812/2018, a budget amendment with no HTML text). Rebuild now ~30 min; keep batches >= 2,000 Leis.
