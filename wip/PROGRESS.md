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
- 10-31: parts 149-190 -> main 5f777e9 (03:47); parts 101-148 -> main 86b31e0 (09:27). Fetch finished 10-31 ("done
  21816"); all 413 Lei parts parsed; full local verify of everything: 21,766 acts clean, audit [].
  parse.py: numberless Leis (nuNorma "0", 1970-72) are lei-YYYY-sn-<idNorma> ("Lei s/n de dd/mm/yyyy"); lettered
  numbers keep the letter (lei-1965-08659-a, Lei 8659-A/1965). No published slug changed.
- Alan (via composer): batches of ~6 parts. Unpublished parts 001-100 wait in corpus.staged/ (out of corpus.d, so the
  autopush never builds them unpublished); %TEMP%\sp-driver\driver.py moves 6 at a time back with PUBLISH after
  check_letters + verify_parts_local on a shadow copy (%TEMP%\sp-shadow) of published + the batch, then waits for
  main (log %TEMP%\sp-driver\log.txt). 095-100 -> main d25e1b8 (10-31 23:12). Each pass ~7 h now: an older Lei
  rewrites the whole history, so every pass rebuilds ~17k acts and re-pushes all ~33k tags.
- fetch.py (coordinator rule 10-31): >= 3 s between requests, <= 5,000 requests per host per UTC day
  (.cache/daily.json, waits for the next UTC day), any challenge stops it for good (.cache/STOPPED).
- 11-01: 089-094 -> main 4f44a8f (10:10). Then (coordinator/Alan: one final batch, since each pass is a ~7 h full
  rebuild) 001-088 verified together (check_letters 4,400 versions 0 mismatches; shadow build 21,766 acts clean,
  audit []) and PUBLISHed at once with the README "Partial" -> "Complete for what it covers" in the same build:
  main 68610da (11:05), 21,765 commits (21,766 versions; lc-2015-1272 on futuro). All 413 Lei parts published;
  claim scripts/world-law/claims/brazil-sao-paulo-law.txt deleted. 49 listed Leis have no HTML text (left out).
- Next (not started): Emendas Constitucionais; real history from the struck-through wordings.

## 2026-11-05 20:05 UTC: assembly-runner (gitlaw-scraper-hp-omen, lexifina-75 runner wave; Alan 11-05)
- Owned by scripts/world-law/assembly-runner (claim, REASSIGNED, gpt-workers/hold-repos). One unattended runner for MG/SP/GO/PA,
  one request in flight per host through gitlaw_common/fetch_scheduler; supervisor entry "brazil-assembly" (runners.json).
- Collector: parse.py --only <series> writes the completed parts (new series only; published parts never rewritten) and the
  runner marks each <part>.PUBLISH.pending; review.py (separate process) runs check_letters.py, a slug/law-key collision check,
  a shadow build of the new parts + check.py + audit_push, then writes the hash-bound .PUBLISH. autopush publishes.
- Series: MG lei/ldl/del/dec (30-lei, 32-ldl, 34-del, 40-dec; list = the 10-30 sitemap, kept fixed); SP dl/decreto (35-dl,
  40-decreto; records added to .cache/index-more.jsonl); GO lei/ld/dec (30-lei, 32-ld, 40-decreto; .cache/<series>-index.json);
  PA lei (30-lei; .cache/lei-index.json, a Lei is judged only once every later Lei is retrieved).
- Status: scripts/world-law/assembly-runner/status.json, log runner.log; stop: create assembly-runner/STOP.
