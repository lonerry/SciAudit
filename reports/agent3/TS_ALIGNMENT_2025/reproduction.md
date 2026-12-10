# Automatic agent experiment (human review pending)

Run: `20261210T1702Z_codex_cli`. Source code base: `f0e8826041d7fa6d2ebb6df0469b27f9c478f25a`; exact executed files and hashes are frozen under the run's `code/` directory.

## Environment and reproduction

Python: 3.12.14 (main, Aug 25 2026, 14:01:42) [MSC v.1944 64 bit (AMD64)]. Platform: Windows-10-10.0.19045-SP0.
Dependencies: `logs/agent3/TS_ALIGNMENT_2025/20261210T1702Z_codex_cli/pip_freeze.txt`.

Windows PowerShell from repository root:

```powershell
& C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -X utf8 scripts/run_agent3.py --run-id NEW_UNIQUE_RUN_ID --model gpt-6.2-sol --top-k 24
.\.venv\Scripts\python.exe -X utf8 scripts/report_agent3.py NEW_UNIQUE_RUN_ID
```

Backend: Codex CLI v0.174.0-alpha.17, existing ChatGPT login, OpenAI provider. An isolated smoke test's CLI banner selected `gpt-6.2-sol`; the experiment explicitly requests that model. The JSON event interface does not expose a server model revision. No Gemini/OpenRouter keys were available. Authentication secrets are not copied. CLI defaults: reasoning effort none (smoke-test banner), temperature/output cap/context window unknown. No explicit context truncation is applied by Python. Each prompt's exact content is logged.

Latest program segment time: 493.59 seconds (the resumed segment only). Completed CLI calls in selected-run logs, including earlier partial-instance work: 26; timed-out calls: ['007_ts_alignment_02']. Available per-call usage totals: {"input_tokens": 595976, "cached_input_tokens": 343808, "output_tokens": 5477, "reasoning_output_tokens": 170}. Timeout usage and cost unavailable (`null`); totals exclude unknown timeout usage. Usage includes CLI system instructions and cached tokens; it is not just article text.

Observed wall interval from manifest creation to its final write: 976.80 seconds, including the timeout and pause before resume. Earlier failed adapter run and smoke test are separate. Pre-resume segment active time: 445.18800000008196 seconds, preserved in `pre_resume_manifest.json`; add it to latest-segment time for total measured program time.

## Pipeline and changes

Each claim has separate fresh CLI calls: facet/query analysis, verification, and self-check. Python ranks all 186 frozen blocks with BM25 plus numeric/table boosts, selects top 24 and expands neighbors (up to 28 candidates). Self-check includes deterministic bid/number coverage checks and a separate model audit; requested follow-up queries search the same full corpus, then a further fresh audit receives added blocks. Numerical coverage checks are lexical diagnostics, not proof of numerical agreement.

The CLI adapter uses a new empty temporary cwd per stage, ignores user configuration, disables shell/apps, does not resume conversations, and rejects tool-execution events. Exact system/user prompts, original CLI stdout/stderr, final answer before parsing, parsed JSON, metadata, candidate scores/context and normalization differences are retained. The agent receives only the current claim, article candidates and that claim's current-stage results. Historical human/LLM answers are not used. Retrieval now indexes headings as well. Generic scientific checking instructions cover ties, majority, metric direction, statistical and causal limits.

The first attempt `20261210T1700Z_codex_cli` stopped after its first analysis call: the adapter mistook a transport-warning item for a tool call. All files remain preserved. The replacement run uses a corrected adapter, fresh run_id and fresh calls; results were not selected against labels. WebSocket 403 warnings trigger the CLI's successful built-in HTTPS fallback. These transport retries are distinct from repeated scientific decisions.

The replacement run's call 007 exceeded its 300-second timeout during a follow-up audit of claim 02. Its prompts and an explicit timeout record are retained; partial process stdout was not persisted by that adapter version, and no final response is claimed. A single technical resume checked unchanged hashes/settings, skipped completed claim 01 and restarted incomplete claim 02 with fresh calls. Previous responses remain available. The final manifest's llm_stats/time describe only the last segment; the totals above aggregate available call metadata. This logging gap is an explicit reproducibility limitation.

`--resume` compares exact input, corpus, executed-code and settings hashes before loading completed records. New runs refuse reused log directories and archive any prior raw output by SHA-256 without inspecting it. The selected-run manifest binds the canonical output to this run. Frozen files are byte-preserved through `.gitattributes`.

## Automatically obtained results

| Instance | Verdict | Evidence | Self-check |
|---|---|---|---|
| ts_alignment_01 | warranted | p03-datasets, p04-forecasting, p05-right-002, p04-anomaly-start, p08-right-001, t03 | retained; follow-up blocks: 0 |
| ts_alignment_02 | overclaimed | t01, t02, t03, t04, t05 | retained; follow-up blocks: 4 |
| ts_alignment_03 | overclaimed | p03-datasets, p04-left-008, p07-right-006, p08-figures, p12-figures, p02-left-001 | retained; follow-up blocks: 4 |
| ts_alignment_04 | overclaimed | t02, t01, p04-left-003 | changed; follow-up blocks: 4 |
| ts_alignment_05 | overclaimed | p04-forecasting, p04-left-003 | retained; follow-up blocks: 3 |
| ts_alignment_06 | warranted | t02 | changed; follow-up blocks: 3 |

### ts_alignment_01

p03-datasets lists 8 forecasting, 10 classification, 6 imputation, and 5 anomaly detection datasets, with classification and anomaly detection evaluations documented in p05-right-002 and p04-anomaly-start. p04-forecasting reports a single-layer linear comparison, p08-right-001 describes the Random variant's initialization, and t03 reports Time-LLM's ECL imputation MSE of 0.009 for LLM and 0.008 for Random.

Self-check: The warranted verdict stands. Added direct results-section evidence for classification and anomaly detection.

**p03-datasets** — section 4.2 Dataset and Reproduction; PDF page 3; 

> For a fair comparison, we evaluate the above LLM4TS models on multiple benchmark datasets, which are used in the experiments of One-Fits-All[44] and Time Series Library Benchmark[32]. (1) Long-term forecasting: ETT (m1, m2, h1, h2), ECL, Weather, Illness, Traffic. (2) Imputation: ETT (m1, m2, h1, h2), ECL and Weather. (3) Anomaly Detection: SMD, SWaT, PSM, SMAP and MSL. (4) Classification: 10 UEA datasets used in One-Fits-All experiments.

**p04-forecasting** — section 5.1 Forecasting; PDF page 4; 

> Forecasting: Table. 2 shows the average forecasting results. Impressively, the Random variant achieves similar performance to, and even outperforms, the original LLM on Time-LLM and S2IP across different scales of forecasting datasets. Among all models and variants, the single-layer linear variant consistently achieves the best results across the majority of forecasting tasks. This finding aligns with the nature of time series data, where it’s sparsity and low information density often lead to overfitting by employing large models [35, 38]. Notably, the reproduced results of Time-LLM are significantly lower than the original reported performance, showing no wins when compared to simpler baselines. Although Time-LLM utilizes cross-attention and in-context learning to align time series data with the language tokens, the Random variant outperforms LLMs across all datasets. This suggests that the language knowledge embedded in the 32-layer LLaMa model used by Time-LLM may not be fully activated. Interestingly, we observed that the use of LLMs does not consistently outperform performance and even degrade it for datasets such as ETTh1, ETTh2, ETTm1, ETTm2, and Illness compared to the original LLM implementation. This also implies that LLMs may be prone to overfitting in time series forecasting tasks. For larger datasets, such as Weather, Traffic, and ECL, LLM models still fail to perform well. Although LLM models like OFA, CALF, and S2IP achieve some victories across various datasets, the improvements are not substantial when compared to other baseline models. In short, the employment of LLMs does not show a strong performance discrepancy, and even degrade the performance over simple baseline in time series forecasting task.

**p05-right-002** — section 5.1 Results; PDF page 5; 

> Classification: In Table. 5, we follow the same experimental setup as in OFA, selecting 10 multivariate datasets from the UEA time series archive. The average results from these datasets are presented in Table 19. Notably, although the LLM model does not outperform all of the simple baseline models, it shows significant

**p04-anomaly-start** — section 5.1 Anomaly Detection; PDF page 4; 

> Anomaly Detection: In Table. 4, we observe the same conclusion as forecasting, that LLM is not the key component for anomaly detection. Anomaly Detection task has imbalanced distribution label, we reported the F1 score in Table 4 and compare four LLM4TS methods with their simple variants. We also include the additional

**p08-right-001** — section 5.3 Modality Alignment; PDF page 8; 

> transform each feature to 𝑁 (0, 1), maintaining the internal structure of the original data rather than aligning time series directly to language. In contrast, random variants—where the multi-head attention and feed-forward layers are randomly initialized and only train the LayerNorm layer—show a more varied feature distribution than LLM due to randomly initialized attention layer. It is also easy to understand that the UMAP plot of Random initialization shows distinct discrepancy with language tokens since the language knowledge is removed. Considering the performance of Random and LLM are similar across 4 time series task, we observe that the internal structure of time series exhibit similar in LLM and Random (See Figure 18 in Appendix E), which further prove our stands that multihead attention trained on language knowledge can potentially raise those irrelevant feature in time series.

**t03** — section 5.1 Results / 5.2 Temporal Dependency; PDF page 6; Table 3

> One-Fits-ALL
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ECL 0.085 0.204 0.087 0.204 0.091 0.213 0.088 0.209 0.086 0.206 0.098 0.222 0.090 0.207
> ETTh1 0.068 0.174 0.067 0.172 0.132 0.236 0.091 0.200 0.115 0.221 0.134 0.237 0.069 0.173
> ETTh2 0.051 0.144 0.050 0.143 0.065 0.169 0.056 0.160 0.059 0.161 0.064 0.168 0.048 0.141
> ETTm1 0.027 0.108 0.042 0.130 0.082 0.181 0.064 0.164 0.069 0.168 0.083 0.182 0.028 0.105
> ETTm2 0.022 0.086 0.026 0.098 0.035 0.118 0.031 0.113 0.031 0.113 0.034 0.116 0.021 0.084
> Weather 0.032 0.058 0.031 0.057 0.035 0.067 0.034 0.066 0.033 0.064 0.036 0.069 0.031 0.056
> Wins 3 3 3 3 0 0 0 0 0 0 0 0 - -
> Time-LLM
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ECL 0.009 0.082 0.008 0.080 0.022 0.123 0.020 0.116 0.032 0.133 0.021 0.119 - -
> ETTh1 0.019 0.093 0.010 0.067 0.063 0.168 0.054 0.151 0.011 0.070 0.010 0.067 - -
> ETTh2 0.032 0.141 0.006 0.051 0.036 0.127 0.077 0.182 0.058 0.160 0.003 0.038 - -
> ETTm1 0.011 0.067 0.006 0.053 0.023 0.097 0.109 0.212 0.056 0.155 0.011 0.069 - -
> ETTm2 0.012 0.071 0.001 0.027 0.015 0.078 0.018 0.081 0.006 0.049 0.002 0.029 - -
> Weather 0.056 0.129 0.014 0.034 0.013 0.037 0.020 0.051 0.013 0.036 0.008 0.030 - -
> Wins 0 0 4 4 0 0 0 0 0 0 3 3 - -
> CALF
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ECL 0.138 0.255 0.199 0.309 0.104 0.225 0.155 0.271 0.121 0.242 0.161 0.271 - -
> ETTh1 0.299 0.306 0.363 0.363 0.267 0.304 0.373 0.389 0.288 0.320 0.421 0.388 - -
> ETTh2 0.288 0.389 0.234 0.344 0.202 0.318 0.205 0.320 0.388 0.402 0.231 0.342 - -
> ETTm1 0.233 0.305 0.246 0.314 0.160 0.235 0.261 0.306 0.167 0.239 0.186 0.215 - -
> ETTm2 0.171 0.291 0.169 0.308 0.105 0.225 0.133 0.257 0.102 0.223 0.132 0.256 - -
> Weather 0.094 0.137 0.091 0.135 0.085 0.134 0.087 0.137 0.087 0.152 0.086 0.149 - -
> Wins 0 0 0 0 5 4 0 0 1 1 0 1 - -
> S2IP
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ECL 0.083 0.204 0.081 0.202 0.078 0.205 0.071 0.191 0.071 0.193 0.067 0.182 - -
> ETTh1 0.049 0.143 0.045 0.138 0.050 0.144 0.269 0.306 0.019 0.088 0.125 0.233 - -
> ETTh2 0.028 0.110 0.126 0.233 0.015 0.083 0.890 0.554 0.085 0.194 0.066 0.168 - -
> ETTm1 0.025 0.104 0.012 0.073 0.022 0.099 0.071 0.163 0.072 0.172 0.147 0.260 - -
> ETTm2 0.005 0.048 0.004 0.042 0.008 0.058 0.047 0.141 0.044 0.136 0.049 0.157 - -
> Weather 0.012 0.051 0.018 0.080 0.010 0.058 0.052 0.105 0.040 0.080 0.111 0.169 - -
> Wins 0 0 2 2 2 2 0 0 1 1 1 1 - -
> Table 3: Imputation Task: All results are averaged from experiments with missing data proportion { 12.5%, 25%, 37.5%, 50% }. We
> highlight the best performer in MSE index by Red and MAE by Blue. Appendix D shows full experiments results


### ts_alignment_02

Time-LLM NoLLM uses 92.04M parameters versus 6657.86M for its LLM (t01) and lowers ETTh2 imputation MSE from 0.032 to 0.003 (t03), but raises Traffic forecasting MSE from 0.424 to 0.434 (t02). The LLM also beats NoLLM on OFA MSL anomaly F1 (82.43% vs 82.00%, t04) and CALF mean classification accuracy (69.78% vs 69.17%, t05). Every Random variant matches its corresponding LLM's parameter count (t01).

Self-check: Table 2 closes the forecasting evidence gap and adds direct counterexamples. The overclaimed verdict stands.

**t01** — section 4.3 Model Variants / 5.1 Results; PDF page 4; Table 1

> #Params of Variants
> Method M. Align Finetune Backbone
> LLM Random Linear Att Trans NoLLM
> OFA ✗ ✓ 6-layers GPT2 82.33 M 82.33 M 1.71 M 4.75 M 7.22 M 1.12 M
> Time-LLM ✓ ✗ 32-layers LLama 6657.86 M 6657.86 M 92.63 M 94.99 M 98.14 M 92.04 M
> CALF ✓ ✓ 6-layers GPT2 180.10 M 180.10 M 17.46 M 22.18 M 28.49 M 16.28 M
> S2IP ✓ ✓ 6-layers GPT2 172.47 M 172.47 M 91.15M 93.52 M 96.66 M 90.56 M
> Table 1: Model Statistics

**t02** — section 5.1 Results; PDF page 5; Table 2

> One-Fits-ALL
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.433 0.435 0.508 0.479 0.432 0.436 0.486 0.452 0.504 0.473 0.431 0.437 0.427 0.426
> ETTh2 0.362 0.399 0.433 0.448 0.361 0.397 0.363 0.401 0.404 0.433 0.356 0.398 0.346 0.394
> ETTm1 0.360 0.394 0.367 0.392 0.372 0.386 0.367 0.388 0.388 0.406 0.364 0.383 0.352 0.383
> ETTm2 0.272 0.332 0.292 0.346 0.270 0.326 0.261 0.322 0.279 0.332 0.259 0.317 0.266 0.326
> Illness 2.209 0.981 1.961 0.920 1.901 0.891 2.209 0.960 2.004 0.928 2.134 0.981 1.925 0.903
> Weather 0.219 0.265 0.243 0.283 0.221 0.266 0.221 0.266 0.225 0.270 0.249 0.281 0.237 0.270
> Traffic 0.428 0.296 0.407 0.281 0.420 0.292 1.061 0.629 0.401 0.278 0.422 0.287 0.414 0.294
> ECL 0.167 0.266 0.163 0.255 0.164 0.258 0.165 0.260 0.164 0.261 0.164 0.257 0.167 0.263
> Wins 2 2 1 1 1 2 0 0 1 1 3 2 - -
> Time-LLM
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.426 0.439 0.417 0.437 0.426 0.441 0.424 0.440 0.438 0.449 0.411 0.431 0.408 0.423
> ETTh2 0.355 0.403 0.361 0.406 0.362 0.403 0.354 0.386 0.359 0.393 0.358 0.395 0.334 0.383
> ETTm1 0.361 0.389 0.352 0.384 0.364 0.395 0.367 0.395 0.360 0.390 0.354 0.389 0.329 0.372
> ETTm2 0.267 0.328 0.266 0.325 0.267 0.329 0.274 0.340 0.274 0.335 0.271 0.333 0.251 0.313
> Illness 1.857 0.907 1.854 0.920 1.788 0.861 1.719 0.822 1.775 0.866 1.870 0.947 - -
> Weather 0.251 0.266 0.236 0.261 0.226 0.263 0.236 0.268 0.240 0.276 0.250 0.273 0.225 0.257
> Traffic 0.424 0.283 0.425 0.285 0.413 0.281 0.420 0.285 0.421 0.282 0.434 0.301 0.388 0.264
> ECL 0.165 0.260 0.169 0.265 0.178 0.273 0.168 0.262 0.161 0.254 0.175 0.270 0.158 0.252
> Wins 0 0 2 3 2 1 2 2 1 1 1 1 - -
> CALF
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.439 0.434 0.446 0.436 0.438 0.429 0.440 0.434 0.439 0.430 0.440 0.432 0.432 0.428
> ETTh2 0.376 0.398 0.375 0.397 0.373 0.395 0.372 0.395 0.374 0.395 0.375 0.397 0.349 0.382
> ETTm1 0.393 0.390 0.396 0.391 0.383 0.383 0.384 0.384 0.383 0.382 0.386 0.386 0.395 0.390
> ETTm2 0.282 0.322 0.281 0.320 0.278 0.318 0.280 0.320 0.278 0.318 0.280 0.320 0.281 0.321
> Illness 2.361 1.035 2.079 0.960 2.001 0.930 2.196 0.991 2.079 0.952 2.154 0.982 - -
> Weather 0.246 0.271 0.255 0.277 0.261 0.280 0.258 0.278 0.257 0.277 0.258 0.277 0.250 0.274
> Traffic 0.459 0.303 0.459 0.306 0.456 0.299 0.466 0.304 0.455 0.298 0.463 0.306 0.439 0.281
> ECL 0.193 0.278 0.189 0.275 0.186 0.271 0.188 0.275 0.186 0.271 0.195 0.280 0.175 0.265
> Wins 1 1 0 0 3 2 1 0 3 7 0 0 - -
> S2IP
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.422 0.442 0.470 0.464 0.410 0.435 0.412 0.4355 0.424 0.442 0.458 0.458 0.406 0.427
> ETTh2 0.366 0.403 0.376 0.412 0.362 0.402 0.363 0.402 0.363 0.404 0.383 0.415 0.347 0.391
> ETTm1 0.351 0.389 0.347 0.386 0.347 0.383 0.355 0.393 0.355 0.394 0.350 0.387 0.343 0.379
> ETTm2 0.273 0.331 0.271 0.329 0.270 0.330 0.272 0.329 0.267 0.327 0.273 0.331 0.257 0.319
> Illness 2.3874 1.052 2.263 1.006 2.234 0.989 2.015 0.927 2.150 0.992 2.056 0.958 - -
> Weather 0.232 0.270 0.230 0.269 0.230 0.270 0.232 0.273 0.231 0.269 0.238 0.274 0.222 0.259
> Traffic 0.400 0.280 0.402 0.280 0.489 0.351 0.460 0.326 0.502 0.351 0.490 0.346 0.405 0.286
> ECL 0.163 0.257 0.167 0.261 0.155 0.250 0.165 0.259 0.168 0.262 0.177 0.270 0.161 0.257
> Wins 1 0 1 3 4 2 1 2 1 1 0 0 - -
> Table 2: Long-Term Forecasting Task: All the results are averaged from 4 different prediction length, 24, 36, 48, 60 for Illness
> and 96, 192, 336, 720 for the others. We highlight the best result in MSE by Red and MAE by Blue. Appendix D shows full
> experiment results

**t03** — section 5.1 Results / 5.2 Temporal Dependency; PDF page 6; Table 3

> One-Fits-ALL
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ECL 0.085 0.204 0.087 0.204 0.091 0.213 0.088 0.209 0.086 0.206 0.098 0.222 0.090 0.207
> ETTh1 0.068 0.174 0.067 0.172 0.132 0.236 0.091 0.200 0.115 0.221 0.134 0.237 0.069 0.173
> ETTh2 0.051 0.144 0.050 0.143 0.065 0.169 0.056 0.160 0.059 0.161 0.064 0.168 0.048 0.141
> ETTm1 0.027 0.108 0.042 0.130 0.082 0.181 0.064 0.164 0.069 0.168 0.083 0.182 0.028 0.105
> ETTm2 0.022 0.086 0.026 0.098 0.035 0.118 0.031 0.113 0.031 0.113 0.034 0.116 0.021 0.084
> Weather 0.032 0.058 0.031 0.057 0.035 0.067 0.034 0.066 0.033 0.064 0.036 0.069 0.031 0.056
> Wins 3 3 3 3 0 0 0 0 0 0 0 0 - -
> Time-LLM
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ECL 0.009 0.082 0.008 0.080 0.022 0.123 0.020 0.116 0.032 0.133 0.021 0.119 - -
> ETTh1 0.019 0.093 0.010 0.067 0.063 0.168 0.054 0.151 0.011 0.070 0.010 0.067 - -
> ETTh2 0.032 0.141 0.006 0.051 0.036 0.127 0.077 0.182 0.058 0.160 0.003 0.038 - -
> ETTm1 0.011 0.067 0.006 0.053 0.023 0.097 0.109 0.212 0.056 0.155 0.011 0.069 - -
> ETTm2 0.012 0.071 0.001 0.027 0.015 0.078 0.018 0.081 0.006 0.049 0.002 0.029 - -
> Weather 0.056 0.129 0.014 0.034 0.013 0.037 0.020 0.051 0.013 0.036 0.008 0.030 - -
> Wins 0 0 4 4 0 0 0 0 0 0 3 3 - -
> CALF
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ECL 0.138 0.255 0.199 0.309 0.104 0.225 0.155 0.271 0.121 0.242 0.161 0.271 - -
> ETTh1 0.299 0.306 0.363 0.363 0.267 0.304 0.373 0.389 0.288 0.320 0.421 0.388 - -
> ETTh2 0.288 0.389 0.234 0.344 0.202 0.318 0.205 0.320 0.388 0.402 0.231 0.342 - -
> ETTm1 0.233 0.305 0.246 0.314 0.160 0.235 0.261 0.306 0.167 0.239 0.186 0.215 - -
> ETTm2 0.171 0.291 0.169 0.308 0.105 0.225 0.133 0.257 0.102 0.223 0.132 0.256 - -
> Weather 0.094 0.137 0.091 0.135 0.085 0.134 0.087 0.137 0.087 0.152 0.086 0.149 - -
> Wins 0 0 0 0 5 4 0 0 1 1 0 1 - -
> S2IP
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ECL 0.083 0.204 0.081 0.202 0.078 0.205 0.071 0.191 0.071 0.193 0.067 0.182 - -
> ETTh1 0.049 0.143 0.045 0.138 0.050 0.144 0.269 0.306 0.019 0.088 0.125 0.233 - -
> ETTh2 0.028 0.110 0.126 0.233 0.015 0.083 0.890 0.554 0.085 0.194 0.066 0.168 - -
> ETTm1 0.025 0.104 0.012 0.073 0.022 0.099 0.071 0.163 0.072 0.172 0.147 0.260 - -
> ETTm2 0.005 0.048 0.004 0.042 0.008 0.058 0.047 0.141 0.044 0.136 0.049 0.157 - -
> Weather 0.012 0.051 0.018 0.080 0.010 0.058 0.052 0.105 0.040 0.080 0.111 0.169 - -
> Wins 0 0 2 2 2 2 0 0 1 1 1 1 - -
> Table 3: Imputation Task: All results are averaged from experiments with missing data proportion { 12.5%, 25%, 37.5%, 50% }. We
> highlight the best performer in MSE index by Red and MAE by Blue. Appendix D shows full experiments results

**t04** — section 5.2 Temporal Dependency / 5.3 Modality Alignment; PDF page 7; Table 4

> Dataset
> Method Variants
> SMD MSL SMAP SWaT PSM Win
> AFO
> LLM 84.23 82.43 68.88 92.58 97.08 1
> Random 84.34 81.17 69.22 92.51 97.08 1
> Linear 86.78 77.50 66.06 92.45 97.20 2
> Att 86.32 77.52 68.91 92.84 94.97 1
> Trans 85.93 77.90 67.08 88.75 96.80 0
> NoLLM 83.89 82.00 66.12 91.63 94.72 0
> Original 86.89 82.45 68.88 94.23 97.13 -
> MLL-emiT
> LLM 82.13 66.74 66.55 86.26 88.01 0
> Random 82.22 66.29 66.88 87.11 85.68 2
> Linear 82.65 66.40 65.62 84.54 88.28 1
> Att 80.50 56.70 65.62 82.57 84.96 0
> Trans 81.18 65.40 65.60 84.56 88.56 2
> NoLLM 82.05 63.33 65.92 82.82 86.03 0
> Original - - - - - -
> FLAC
> LLM 83.14 83.04 67.44 94.13 94.75 2
> Random 83.50 83.02 67.40 94.13 96.63 1
> Linear 84.31 74.56 66.19 91.02 94.58 0
> Att 83.68 83.04 68.87 87.02 96.76 2
> Trans 84.41 72.64 66.27 87.24 95.07 1
> NoLLM 82.82 83.04 67.32 94.13 96.70 2
> Original - - - - - -
> PI2S
> LLM 81.17 77.93 68.94 81.45 95.17 0
> Random 81.44 77.98 68.10 81.46 95.44 1
> Linear 82.99 78.11 70.78 79.23 96.45 2
> Att 80.35 68.52 67.80 80.08 96.85 1
> Trans 80.66 69.04 66.31 80.94 96.29 0
> NoLLM 81.28 79.45 68.83 79.24 96.14 1
> Original - - - - - -
> Table 4: Anomaly Detection Task: We calculate the F1 score
> (%) for each experiment and highlight the best performance
> compared in 6 different models by Red. Appendix D shows
> full experiment results for Precision and Recall

**t05** — section 5.2 Temporal Dependency / 5.3 Modality Alignment; PDF page 7; Table 5

> Method LLM Random LN Att Trans NoLLM
> OFA 71.82 72.21 71.06 72.25 71.77 72.18
> Time-LLM 37.68 37.38 37.32 35.24 36.63 40.83
> CALF 69.78 69.46 70.19 70.43 70.29 69.17
> S2IP 68.96 68.73 67.65 69.00 67.71 69.15
> Table 5: Multivariate Classification Task: We calculate the
> Accuracy (%) by averaging the results from 10 classification
> dataset. We highlight the best results by Red. Appendix D
> shows full experiment results.


### ts_alignment_03

p03-datasets and p04-left-008 document four benchmark task families: long-term forecasting, imputation, anomaly detection, and classification. p08-figures illustrates OFA on ETTh1, p12-figures adds S2IP on ETTh1 and Illness plus UMAP comparisons for four models, and p07-right-006 reports centroid mapping toward N(0, 1) with persistent variance differences. These experiments do not establish coverage of all time-series tasks, and p02-left-001 describes a forecasting-focused predecessor without establishing priority.

Self-check: The overclaimed verdict stands. The new benchmark and figure blocks clarify the scope of the evaluation and alignment analysis. The qualified priority claim remains unverified.

**p03-datasets** — section 4.2 Dataset and Reproduction; PDF page 3; 

> For a fair comparison, we evaluate the above LLM4TS models on multiple benchmark datasets, which are used in the experiments of One-Fits-All[44] and Time Series Library Benchmark[32]. (1) Long-term forecasting: ETT (m1, m2, h1, h2), ECL, Weather, Illness, Traffic. (2) Imputation: ETT (m1, m2, h1, h2), ECL and Weather. (3) Anomaly Detection: SMD, SWaT, PSM, SMAP and MSL. (4) Classification: 10 UEA datasets used in One-Fits-All experiments.

**p04-left-008** — section 4.3 Model Variants / 5.1 Results; PDF page 4; 

> Series Modeling? To validate the effectiveness of Language knowledge, we implement intensive ablation study in four significant tasks. As Time-LLM, CALF, S2IP are specific forecasting models without implementation for other tasks. We use the benchmark implementation from Time Series Library [32] to preprocess data and change only the projection head for the downstream task. To be a fair comparison, we keep the original implementation and parameters given by the authors and we search for the best learning rate for model convergence for other tasks.

**p07-right-006** — section 5.2 Temporal Dependency / 5.3 Modality Alignment; PDF page 7; 

> As shown in Figure. 3, we find that fine-tuning LayerNorm layer with pre-trained LLM only maps the centroid of time series data to N (0, 1) instead of actual alignment in token level, where time series modality displays higher variance before and after LLM. This leads to high similarity in mean feature maps after passing through the LLM (row 1). The identical observation is also found in S2IP and TimeLLM (See Figures in Appendix E). This is because the pre-trained multi-head attention performs a role to re-distribute

**p08-figures** — section 5.3 Modality Alignment; PDF page 8; Figures 1–3

> Figure 1: Residual ACF and forecasting plots of OFA on ETTh1 dataset. The Durbin-Watson Statistic for LLM, Linear and NoLLM
> are 0.3210, 0.3383, 0.3325
> Figure 2: Residual ACF and forecasting plots of OFA on Illness dataset. The Average Durbin-Watson Statistic for LLM, Linear
> and NoLLM are 0.127, 0.170, 0.167
> Figure 3: OFA on ETTh1 Dataset: (Column 1): Feature Map before Backbone. (Column 2): Feature Map after Backbone, GPT2
> Backbone displays a "pseudo-alignment" behaviour. (Column 3): UMAP Plot of Random and LLM Backbone, "Pseudo-alignment"
> simply transfer the centroid of TS token without interactions between language and TS.

**p12-figures** — section Appendix E Additional Visualization; PDF page 12; Figures 5–7

> Figure 5: S2IP on ETTh1 Dataset: (Column 1): Feature Map before Backbone. (Column 2): Feature Map after Backbone. (Column
> 3): UMAP Plot of Random and LLM Backbone.
> Figure 6: S2IP on Illness Dataset: (Column 1): Feature Map before Backbone. (Column 2): Feature Map after Backbone. (Column
> 3): UMAP Plot of Random and LLM Backbone.
> (a) OFA and Random UMAP Representation (b) TimeLLM and Random UMAP Representation
> (c) CALF and Random UMAP Representation (d) S2IP and Random UMAP Representation
> Figure 7: Time Series Tokens UMAP Plots Comparison between Random Initialization and Pre-trained LLM

**p02-left-001** — section 1 Introduction / 2 Related Works; PDF page 2; 

> that the reprogramming techniques, such as fine-tuning LayerNorm and multihead attention alignment to text prototypes, can capture the underlying data manifold of time series from a language perspective. However, we argue that the impressive results come from the sparsity and internal structure of time series instead of language knowledge. In addition, many linear-based evidence such as (DLinear[38], FITS[35] and OLS[30]) can achieve SOTA performance without the complexity of LLMs on time series forecasting task. Moreover, time series data often exhibit sparse, stronger temporal correlation than language. For instance, a word at the end of the sentence may be strongly correlated with the word at the beginning of the sentence while a time reading often correlates to its adjacent readings given the fact of decaying autocorrelation [27]. Furthermore, time series data naturally exhibit stronger temporal relationships, such as seasonal and trend patterns over certain time lags, whereas language data rarely displays such clear patterns in real-world contexts. The temporal dependencies in language are more contextual and less deterministic. Words influence each other based on meaning, syntax, and grammar, rather than strictly on past values, making the attention mechanism fit more on text data than time series [38]. Although an existing work [28] has discussed the impacts of LLM for time series data, the paper is limited to forecasting tasks with incomplete studies for other important tasks and lacks of in-depth understanding of the reprogramming mechanism of LLMs. It still remains unclear if LLMs capture the time dependency effectively as a simple model and why LLMs can perform time series tasks with reprogramming techniques.


### ts_alignment_04

p04-left-003 defines Linear, and t01 identifies it as the third variant, labeled LN in t02. Comparing the lowest reported horizon-averaged scores across all t02 columns, Linear leads only on ECL (MSE 0.155, MAE 0.250), giving it 1 of 8 wins per metric against the 5 needed for a majority. Excluding Original and counting ties, Linear leads on 3 of 8 datasets for MSE and 2 of 8 for MAE.

Self-check: Table 2 resolves the evidence gap and shows that Linear falls short of a majority even when ties count and the Original columns are excluded.

**t02** — section 5.1 Results; PDF page 5; Table 2

> One-Fits-ALL
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.433 0.435 0.508 0.479 0.432 0.436 0.486 0.452 0.504 0.473 0.431 0.437 0.427 0.426
> ETTh2 0.362 0.399 0.433 0.448 0.361 0.397 0.363 0.401 0.404 0.433 0.356 0.398 0.346 0.394
> ETTm1 0.360 0.394 0.367 0.392 0.372 0.386 0.367 0.388 0.388 0.406 0.364 0.383 0.352 0.383
> ETTm2 0.272 0.332 0.292 0.346 0.270 0.326 0.261 0.322 0.279 0.332 0.259 0.317 0.266 0.326
> Illness 2.209 0.981 1.961 0.920 1.901 0.891 2.209 0.960 2.004 0.928 2.134 0.981 1.925 0.903
> Weather 0.219 0.265 0.243 0.283 0.221 0.266 0.221 0.266 0.225 0.270 0.249 0.281 0.237 0.270
> Traffic 0.428 0.296 0.407 0.281 0.420 0.292 1.061 0.629 0.401 0.278 0.422 0.287 0.414 0.294
> ECL 0.167 0.266 0.163 0.255 0.164 0.258 0.165 0.260 0.164 0.261 0.164 0.257 0.167 0.263
> Wins 2 2 1 1 1 2 0 0 1 1 3 2 - -
> Time-LLM
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.426 0.439 0.417 0.437 0.426 0.441 0.424 0.440 0.438 0.449 0.411 0.431 0.408 0.423
> ETTh2 0.355 0.403 0.361 0.406 0.362 0.403 0.354 0.386 0.359 0.393 0.358 0.395 0.334 0.383
> ETTm1 0.361 0.389 0.352 0.384 0.364 0.395 0.367 0.395 0.360 0.390 0.354 0.389 0.329 0.372
> ETTm2 0.267 0.328 0.266 0.325 0.267 0.329 0.274 0.340 0.274 0.335 0.271 0.333 0.251 0.313
> Illness 1.857 0.907 1.854 0.920 1.788 0.861 1.719 0.822 1.775 0.866 1.870 0.947 - -
> Weather 0.251 0.266 0.236 0.261 0.226 0.263 0.236 0.268 0.240 0.276 0.250 0.273 0.225 0.257
> Traffic 0.424 0.283 0.425 0.285 0.413 0.281 0.420 0.285 0.421 0.282 0.434 0.301 0.388 0.264
> ECL 0.165 0.260 0.169 0.265 0.178 0.273 0.168 0.262 0.161 0.254 0.175 0.270 0.158 0.252
> Wins 0 0 2 3 2 1 2 2 1 1 1 1 - -
> CALF
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.439 0.434 0.446 0.436 0.438 0.429 0.440 0.434 0.439 0.430 0.440 0.432 0.432 0.428
> ETTh2 0.376 0.398 0.375 0.397 0.373 0.395 0.372 0.395 0.374 0.395 0.375 0.397 0.349 0.382
> ETTm1 0.393 0.390 0.396 0.391 0.383 0.383 0.384 0.384 0.383 0.382 0.386 0.386 0.395 0.390
> ETTm2 0.282 0.322 0.281 0.320 0.278 0.318 0.280 0.320 0.278 0.318 0.280 0.320 0.281 0.321
> Illness 2.361 1.035 2.079 0.960 2.001 0.930 2.196 0.991 2.079 0.952 2.154 0.982 - -
> Weather 0.246 0.271 0.255 0.277 0.261 0.280 0.258 0.278 0.257 0.277 0.258 0.277 0.250 0.274
> Traffic 0.459 0.303 0.459 0.306 0.456 0.299 0.466 0.304 0.455 0.298 0.463 0.306 0.439 0.281
> ECL 0.193 0.278 0.189 0.275 0.186 0.271 0.188 0.275 0.186 0.271 0.195 0.280 0.175 0.265
> Wins 1 1 0 0 3 2 1 0 3 7 0 0 - -
> S2IP
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.422 0.442 0.470 0.464 0.410 0.435 0.412 0.4355 0.424 0.442 0.458 0.458 0.406 0.427
> ETTh2 0.366 0.403 0.376 0.412 0.362 0.402 0.363 0.402 0.363 0.404 0.383 0.415 0.347 0.391
> ETTm1 0.351 0.389 0.347 0.386 0.347 0.383 0.355 0.393 0.355 0.394 0.350 0.387 0.343 0.379
> ETTm2 0.273 0.331 0.271 0.329 0.270 0.330 0.272 0.329 0.267 0.327 0.273 0.331 0.257 0.319
> Illness 2.3874 1.052 2.263 1.006 2.234 0.989 2.015 0.927 2.150 0.992 2.056 0.958 - -
> Weather 0.232 0.270 0.230 0.269 0.230 0.270 0.232 0.273 0.231 0.269 0.238 0.274 0.222 0.259
> Traffic 0.400 0.280 0.402 0.280 0.489 0.351 0.460 0.326 0.502 0.351 0.490 0.346 0.405 0.286
> ECL 0.163 0.257 0.167 0.261 0.155 0.250 0.165 0.259 0.168 0.262 0.177 0.270 0.161 0.257
> Wins 1 0 1 3 4 2 1 2 1 1 0 0 - -
> Table 2: Long-Term Forecasting Task: All the results are averaged from 4 different prediction length, 24, 36, 48, 60 for Illness
> and 96, 192, 336, 720 for the others. We highlight the best result in MSE by Red and MAE by Blue. Appendix D shows full
> experiment results

**t01** — section 4.3 Model Variants / 5.1 Results; PDF page 4; Table 1

> #Params of Variants
> Method M. Align Finetune Backbone
> LLM Random Linear Att Trans NoLLM
> OFA ✗ ✓ 6-layers GPT2 82.33 M 82.33 M 1.71 M 4.75 M 7.22 M 1.12 M
> Time-LLM ✓ ✗ 32-layers LLama 6657.86 M 6657.86 M 92.63 M 94.99 M 98.14 M 92.04 M
> CALF ✓ ✓ 6-layers GPT2 180.10 M 180.10 M 17.46 M 22.18 M 28.49 M 16.28 M
> S2IP ✓ ✓ 6-layers GPT2 172.47 M 172.47 M 91.15M 93.52 M 96.66 M 90.56 M
> Table 1: Model Statistics

**p04-left-003** — section 4.3 Model Variants / 5.1 Results; PDF page 4; 

> Linear is a model variant where the LLM backbone is replaced by a simple linear and LayerNorm layer. This is motivated by previous lightweight works such as DLinear[38] and FITS[35]. We hypothesize that the inherent sparsity of time series data makes it more conducive to learning through linear functions, offering a more efficient approach compared to complex LLM architectures.


### ts_alignment_05

p04-forecasting reports that simpler variants sometimes forecast better than LLM variants, and p04-left-003 cites FITS [35] and DLinear [38] as motivation for a sparsity hypothesis. Table 2 remains absent, and the supplied evidence does not establish how often large models overfit or whether sparsity and low information density cause it.

Self-check: The new blocks report task performance and residual diagnostics. The evidence still supports keeping the overclaimed verdict and retaining the two directly relevant citations.

**p04-forecasting** — section 5.1 Forecasting; PDF page 4; 

> Forecasting: Table. 2 shows the average forecasting results. Impressively, the Random variant achieves similar performance to, and even outperforms, the original LLM on Time-LLM and S2IP across different scales of forecasting datasets. Among all models and variants, the single-layer linear variant consistently achieves the best results across the majority of forecasting tasks. This finding aligns with the nature of time series data, where it’s sparsity and low information density often lead to overfitting by employing large models [35, 38]. Notably, the reproduced results of Time-LLM are significantly lower than the original reported performance, showing no wins when compared to simpler baselines. Although Time-LLM utilizes cross-attention and in-context learning to align time series data with the language tokens, the Random variant outperforms LLMs across all datasets. This suggests that the language knowledge embedded in the 32-layer LLaMa model used by Time-LLM may not be fully activated. Interestingly, we observed that the use of LLMs does not consistently outperform performance and even degrade it for datasets such as ETTh1, ETTh2, ETTm1, ETTm2, and Illness compared to the original LLM implementation. This also implies that LLMs may be prone to overfitting in time series forecasting tasks. For larger datasets, such as Weather, Traffic, and ECL, LLM models still fail to perform well. Although LLM models like OFA, CALF, and S2IP achieve some victories across various datasets, the improvements are not substantial when compared to other baseline models. In short, the employment of LLMs does not show a strong performance discrepancy, and even degrade the performance over simple baseline in time series forecasting task.

**p04-left-003** — section 4.3 Model Variants / 5.1 Results; PDF page 4; 

> Linear is a model variant where the LLM backbone is replaced by a simple linear and LayerNorm layer. This is motivated by previous lightweight works such as DLinear[38] and FITS[35]. We hypothesize that the inherent sparsity of time series data makes it more conducive to learning through linear functions, offering a more efficient approach compared to complex LLM architectures.


### ts_alignment_06

In t02, the pretrained LLM has the strictly lowest error among the reproduced variants in 7 of 64 within-family dataset–metric comparisons. Time-LLM on ETTh1 has higher MSE and MAE than NoLLM (0.426 and 0.439 versus 0.411 and 0.431), while One-Fits-ALL on Weather has slightly lower errors than its best simpler variant (0.219 and 0.265 versus 0.221 and 0.266).

Self-check: Table 2 supplies the missing comparisons and supports the claim as a summary of the evaluated long-term forecasting benchmarks.

**t02** — section 5.1 Results; PDF page 5; Table 2

> One-Fits-ALL
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.433 0.435 0.508 0.479 0.432 0.436 0.486 0.452 0.504 0.473 0.431 0.437 0.427 0.426
> ETTh2 0.362 0.399 0.433 0.448 0.361 0.397 0.363 0.401 0.404 0.433 0.356 0.398 0.346 0.394
> ETTm1 0.360 0.394 0.367 0.392 0.372 0.386 0.367 0.388 0.388 0.406 0.364 0.383 0.352 0.383
> ETTm2 0.272 0.332 0.292 0.346 0.270 0.326 0.261 0.322 0.279 0.332 0.259 0.317 0.266 0.326
> Illness 2.209 0.981 1.961 0.920 1.901 0.891 2.209 0.960 2.004 0.928 2.134 0.981 1.925 0.903
> Weather 0.219 0.265 0.243 0.283 0.221 0.266 0.221 0.266 0.225 0.270 0.249 0.281 0.237 0.270
> Traffic 0.428 0.296 0.407 0.281 0.420 0.292 1.061 0.629 0.401 0.278 0.422 0.287 0.414 0.294
> ECL 0.167 0.266 0.163 0.255 0.164 0.258 0.165 0.260 0.164 0.261 0.164 0.257 0.167 0.263
> Wins 2 2 1 1 1 2 0 0 1 1 3 2 - -
> Time-LLM
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.426 0.439 0.417 0.437 0.426 0.441 0.424 0.440 0.438 0.449 0.411 0.431 0.408 0.423
> ETTh2 0.355 0.403 0.361 0.406 0.362 0.403 0.354 0.386 0.359 0.393 0.358 0.395 0.334 0.383
> ETTm1 0.361 0.389 0.352 0.384 0.364 0.395 0.367 0.395 0.360 0.390 0.354 0.389 0.329 0.372
> ETTm2 0.267 0.328 0.266 0.325 0.267 0.329 0.274 0.340 0.274 0.335 0.271 0.333 0.251 0.313
> Illness 1.857 0.907 1.854 0.920 1.788 0.861 1.719 0.822 1.775 0.866 1.870 0.947 - -
> Weather 0.251 0.266 0.236 0.261 0.226 0.263 0.236 0.268 0.240 0.276 0.250 0.273 0.225 0.257
> Traffic 0.424 0.283 0.425 0.285 0.413 0.281 0.420 0.285 0.421 0.282 0.434 0.301 0.388 0.264
> ECL 0.165 0.260 0.169 0.265 0.178 0.273 0.168 0.262 0.161 0.254 0.175 0.270 0.158 0.252
> Wins 0 0 2 3 2 1 2 2 1 1 1 1 - -
> CALF
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.439 0.434 0.446 0.436 0.438 0.429 0.440 0.434 0.439 0.430 0.440 0.432 0.432 0.428
> ETTh2 0.376 0.398 0.375 0.397 0.373 0.395 0.372 0.395 0.374 0.395 0.375 0.397 0.349 0.382
> ETTm1 0.393 0.390 0.396 0.391 0.383 0.383 0.384 0.384 0.383 0.382 0.386 0.386 0.395 0.390
> ETTm2 0.282 0.322 0.281 0.320 0.278 0.318 0.280 0.320 0.278 0.318 0.280 0.320 0.281 0.321
> Illness 2.361 1.035 2.079 0.960 2.001 0.930 2.196 0.991 2.079 0.952 2.154 0.982 - -
> Weather 0.246 0.271 0.255 0.277 0.261 0.280 0.258 0.278 0.257 0.277 0.258 0.277 0.250 0.274
> Traffic 0.459 0.303 0.459 0.306 0.456 0.299 0.466 0.304 0.455 0.298 0.463 0.306 0.439 0.281
> ECL 0.193 0.278 0.189 0.275 0.186 0.271 0.188 0.275 0.186 0.271 0.195 0.280 0.175 0.265
> Wins 1 1 0 0 3 2 1 0 3 7 0 0 - -
> S2IP
> LLM Random LN Att Trans NoLLM Original
> Dataset
> MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE MSE MAE
> ETTh1 0.422 0.442 0.470 0.464 0.410 0.435 0.412 0.4355 0.424 0.442 0.458 0.458 0.406 0.427
> ETTh2 0.366 0.403 0.376 0.412 0.362 0.402 0.363 0.402 0.363 0.404 0.383 0.415 0.347 0.391
> ETTm1 0.351 0.389 0.347 0.386 0.347 0.383 0.355 0.393 0.355 0.394 0.350 0.387 0.343 0.379
> ETTm2 0.273 0.331 0.271 0.329 0.270 0.330 0.272 0.329 0.267 0.327 0.273 0.331 0.257 0.319
> Illness 2.3874 1.052 2.263 1.006 2.234 0.989 2.015 0.927 2.150 0.992 2.056 0.958 - -
> Weather 0.232 0.270 0.230 0.269 0.230 0.270 0.232 0.273 0.231 0.269 0.238 0.274 0.222 0.259
> Traffic 0.400 0.280 0.402 0.280 0.489 0.351 0.460 0.326 0.502 0.351 0.490 0.346 0.405 0.286
> ECL 0.163 0.257 0.167 0.261 0.155 0.250 0.165 0.259 0.168 0.262 0.177 0.270 0.161 0.257
> Wins 1 0 1 3 4 2 1 2 1 1 0 0 - -
> Table 2: Long-Term Forecasting Task: All the results are averaged from 4 different prediction length, 24, 36, 48, 60 for Illness
> and 96, 192, 336, 720 for the others. We highlight the best result in MSE by Red and MAE by Blue. Appendix D shows full
> experiment results

## Validation and limits

JSON Schema and bid checks passed; exactly six unique ordered IDs match frozen inputs. Corpus/input/output hashes match. All claims have retrieval, verification and deterministic/model self-check traces, and evidence IDs come from retrieved candidates. The existing 12-claim P17/P50 submission passes its checker; nine tests pass, including transport-warning acceptance, tool-use rejection and heading retrieval. New logs pass a credential-pattern scan. Existing submission and human materials are unchanged.

These are automatic raw predictions, not human-verified annotations. Finite lexical retrieval can miss evidence. The fixed text corpus limits access to images/formulas and unavailable appendices; author assertions of priority or causality cannot substitute for missing experiments. An unresolved model request for evidence remains a limitation. No baseline metrics are recomputed, and no scientific verdict is hardcoded in tests.

A person must check all six claims, selected excerpts and calculations against the original PDF, record actual corrections and time, and obtain independent review before final annotation/submission. `human_review_pending.jsonl` is only a blank review form, not a valid human annotation. No corrected/review/final records were created.
