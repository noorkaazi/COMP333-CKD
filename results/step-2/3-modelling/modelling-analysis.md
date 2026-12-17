This is the final snippet we kept for the modelling stage of our pipeline:
```
validation = pd.DataFrame(cv_results)
validation.to_csv(OUT/ "cross_validation_results.csv", index=False)
best = validation.query("stage == 'feature_selection'").sort_values(
    ["cv_f1", "model"], ascending=[False,True]).iloc[0]
BEST_MODEL = best.model
print("Final model family chosen by CV:", BEST_MODEL)

old_train_mask = source_train.ne("Kaggle CKD")
old_test_mask = source_test.ne("Kaggle CKD")
two_source = {}
for name in MODELS:
    p = make_pipeline("feature_selection",name)
    p.fit(X_train.loc[old_train_mask], y_train.loc[old_train_mask])
    two_source[name] = p
```
Compared to DeepSeek:
- `sort_values(["cv_f1","model"], ascending=[False,True])` is a cleaner tie-break. It's simpler than the pooled-SD rule proposed.
- Looping over both models for the ablation is an improvement from DeepSeek's version only refitting the winner. That way, we report the ablation for the family not selected. -> This is what DeepSeek said when the final version was sent to it and asked what it thought.

Compared to ChatGPT:
- 
