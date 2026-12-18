# Analysis
 
**Testing and evaluation:**
 
Both LLM responses suggested replacing our Phase 1 testing with one shared procedure. Every model would go through the same pipeline and CV folds, the model would be chosen on CV before touching the test set, and every model would then be scored once on the held-out data. Both also recommended F1 with CKD as the positive class, alongside precision, recall, specificity and balanced accuracy, an always-predict-CKD comparator, results broken down by dataset, and stratifying by dataset and label together. We kept all of this in the final pipeline.
 
However, Deepseek's sketch stratified the pooled data with a single split. With a single split, adding the Kaggle dataset would also change which UCI and BD-KDD rows ended up in the test set. We decided to split the UCI and BD-KDD rows separately from the Kaggle rows, using the same seed and ratio for both. The two-source and three-source models could then be compared on exactly the same 278 test rows. Also, the responses said to choose the best model on CV in general. We chose the model family only from the feature selection stage, so that the final model reflects the full preparation pipeline we were evaluating.
 
Moreover, DeepSeek suggested bootstrap confidence intervals and repeated CV to deal with the small test set. We left these out, because pooling the three datasets grew the test set from 40 rows to 610, and the CV standard deviation is already reported for every stage. Out of the two designs it compared for measuring data preparation, we went with cumulative stages instead of ablation, since they are easier to follow in a report. I also added things the LLM did not suggest: CV F1 is shown next to test F1 in the same results table, every results table is saved to CSV, and the exact train and test files are exported for the direct LLM prediction comparison.
 
Otherwise, we kept the LLM's recommended structure. The final testing section is a fair, single-pass evaluation that is easy to reproduce, and its comparator and dataset breakdown make the results easier to interpret.
 
