After looking over the recommendations proposed by both ChatGPT and DeepSeek, here are the changes that were implemented directly in the Google Colab.

1. Print additional dataframe information - ChatGPT
ChatGPT proposed us to directly print which dataframe corresponds to which dataset file name for easier interpretation. We did this by adding these lines after every dataframe reads from its file:
```
dataset_info = {
    "Dataset 1 - CKD Risk Disease Prediction": df1,
    "Dataset 2 - CKD Dataset": df2,
    "Dataset 3 - Bangladesh CKD": df3
}
```
Since our dataframe variable names are numbered, printing the name of the file associated with each dataframe enhances readability, especially for users who are not familiar with the datasets.

2. Be more explicit in reason for removal of first 2 rows in Dataset 2 - ChatGPT
ChatGPT recommended explicitly printing the first two rows to be removed, so that the user can see why they are not to be considered, since they are not patient data.  

3. Print more information per dataframe/set and per column - DeepSeek
We added these lines recommended by DeepSeek in the loop that iterates through the 3 dataframes:
```
miss = pd.DataFrame({
        "dtype": df.dtypes,
        "n_missing": df.isna().sum(),
        "pct_missing": (df.isna().mean()*100).round(2),
        "n_unique": df.nunique(dropna=True),
    }).sort_values("pct_missing", ascending=False)
    print(f"\n=== {i} ===")
    display(miss)
```

Overall, ChatGPT and DeepSeek have provided important feedback and modifications to the data discovery step. ChatGPT provided small meaningful changes, while DeepSeek fewer changes that would positively affect our implementation, but when it did, it explained it well and gave in-dept an analysis. The two models have their strengths, a combination of the two is best, especially for the stage of preliminary exploration. Using the models helped us have a deeper understanding of the datasets at hand, and display additional meaningful information for outside users.
