# Policy-grounded support checker

A local demo app for support teams. It accepts a policy document and customer question, asks Gemini in one structured request to draft an answer using only that policy and review every answer claim as `supported`, `contradicted`, `unsupported`, or `uncertain`. Any evidence quote that is not an exact substring of the supplied policy is rejected and downgraded to `uncertain`.

The review is a human aid, not an automatic approval system. A matching policy quote can still fail to prove the full claim. Read the answer and evidence before using them.

## Data and API key

The included policy is fictional. Google says Gemini API Free-tier prompts and outputs may be used to improve Google products. Do not send confidential company policies, internal documents, or personal customer data with a Free-tier key. Use public or synthetic data for this demo. See [Gemini pricing and data use](https://ai.google.dev/gemini-api/docs/pricing).

The key is read from `GEMINI_API_KEY` in your local environment or from Streamlit app secrets when hosted; it is never stored in this repository or passed to browser JavaScript. Google documents this environment-variable setup in its [Gemini quick start](https://ai.google.dev/gemini-api/docs/get-started). The default model is `gemini-3.5-flash-lite`, a cost-efficient model for simple processing; the model can be changed with `GEMINI_MODEL` or in the app.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
export GEMINI_API_KEY="your_key_here"
streamlit run app.py
```

Get a key from [Google AI Studio](https://aistudio.google.com/apikey). Keep it in your shell environment locally, or add `GEMINI_API_KEY = "your_key_here"` to the app Secrets in Streamlit Community Cloud. Never commit the key. `.env.example` shows the variable name without a real key.

The app starts with `examples/company_policy.md`. You can edit the policy in the sidebar or upload a UTF-8 `.txt` or `.md` file. Enter a customer question and select **Draft answer and check grounding**.

## Example customer questions

Try these questions against the included fictional policy. Verdicts are expected examples; Gemini may phrase its answer differently, so review the evidence quote as well.

| Customer question | Expected result |
| --- | --- |
| “Can I return an unopened item 20 days after delivery?” | **Supported** — unopened items are returnable within 30 days. |
| “I opened the item but changed my mind. Can I return it?” | **Contradicted** — opened items cannot be returned unless damaged or defective. |
| “How long does a refund take after my return is inspected?” | **Supported** — SampleCo begins processing an approved refund within 7 business days; the bank may take longer. |
| “How long will a warranty repair take?” | **Uncertain** — the sample policy does not specify repair timelines. |
| “My shipping label was created. Can I still cancel the order?” | **Contradicted** — an order may no longer be cancelled once a shipping label has been created. |

## Project files

- `app.py`: Streamlit interface.
- `src/gemini_service.py`: Gemini answer generation and claim review.
- `src/grounded_checker.py`: dependency-free lexical baseline CLI.
- `examples/company_policy.md`: fictional policy used by the app.
- `examples/*.txt`: small lexical-checker examples.
- `tests/test_grounded_checker.py`: baseline checker tests.

Run baseline tests with:

```bash
python3 -m unittest discover -s tests -v
```

## Known limits

Gemini can still misunderstand a policy or judge evidence incorrectly. The exact-quote check proves only that the quote exists in the policy, not that the quote supports the whole claim. The baseline CLI also relies on word overlap and misses paraphrases, scope, quantities, and contradictions. Keep a human reviewer in the loop.
