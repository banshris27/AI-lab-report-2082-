import pandas as pd
import numpy as np

# Create Play Tennis Dataset
data = {
    'Day': ['D1','D2','D3','D4','D5','D6','D7','D8','D9','D10','D11','D12','D13','D14'],
    'Outlook': ['Sunny','Sunny','Overcast','Rain','Rain','Rain','Overcast','Sunny','Sunny','Rain','Sunny','Overcast','Overcast','Rain'],
    'Temperature': ['Hot','Hot','Hot','Mild','Cool','Cool','Cool','Mild','Cool','Mild','Mild','Mild','Hot','Mild'],
    'Humidity': ['High','High','High','High','Normal','Normal','Normal','High','Normal','Normal','Normal','High','Normal','High'],
    'Wind': ['Weak','Strong','Weak','Weak','Weak','Strong','Strong','Weak','Weak','Weak','Strong','Strong','Weak','Strong'],
    'Play_Tennis': ['No','No','Yes','Yes','Yes','No','Yes','No','Yes','Yes','Yes','Yes','Yes','No']
}

df = pd.DataFrame(data)

# Display the dataset in tabular format
print("\n=== Play Tennis Dataset ===")
print(df.to_string(index=False))

# Split features and labels
X, y = df.drop(["Play_Tennis","Day"], axis=1), df["Play_Tennis"]

# Accuracy function
def accuracy_score(y_true, y_pred):
    return round(float(sum(y_pred == y_true))/float(len(y_true)) * 100, 2)

# Naive Bayes Classifier
class NaiveBayes:
    def __init__(self):
        self.features = list
        self.likelihoods = {}
        self.class_priors = {}
        self.pred_priors = {}

        self.X_train = np.array
        self.y_train = np.array
        self.train_size = int
        self.num_feats = int

    def fit(self, X, y):
        self.features = list(X.columns)
        self.X_train = X
        self.y_train = y
        self.train_size = X.shape[0]
        self.num_feats = X.shape[1]

        for feature in self.features:
            self.likelihoods[feature] = {}
            self.pred_priors[feature] = {}

            for feat_val in np.unique(self.X_train[feature]):
                self.pred_priors[feature].update({feat_val: 0})
                for outcome in np.unique(self.y_train):
                    self.likelihoods[feature].update({feat_val+'_'+outcome:0})
                    self.class_priors.update({outcome: 0})

        self._calc_class_prior()
        self._calc_likelihoods()
        self._calc_predictor_prior()

    def _calc_class_prior(self):
        for outcome in np.unique(self.y_train):
            outcome_count = sum(self.y_train == outcome)
            self.class_priors[outcome] = outcome_count / self.train_size

    def _calc_likelihoods(self):
        for feature in self.features:
            for outcome in np.unique(self.y_train):
                outcome_count = sum(self.y_train == outcome)
                feat_likelihood = self.X_train[feature][self.y_train[self.y_train == outcome].index.values.tolist()].value_counts().to_dict()
                for feat_val, count in feat_likelihood.items():
                    self.likelihoods[feature][feat_val + '_' + outcome] = count/outcome_count

    def _calc_predictor_prior(self):
        for feature in self.features:
            feat_vals = self.X_train[feature].value_counts().to_dict()
            for feat_val, count in feat_vals.items():
                self.pred_priors[feature][feat_val] = count/self.train_size

    def predict(self, X):
        results = []
        X = np.array(X)
        for query in X:
            probs_outcome = {}
            for outcome in np.unique(self.y_train):
                prior = self.class_priors[outcome]
                likelihood = 1
                for feat, feat_val in zip(self.features, query):
                    likelihood *= self.likelihoods[feat][feat_val + '_' + outcome]
                posterior = (likelihood * prior)
                probs_outcome[outcome] = posterior
            result = max(probs_outcome, key = lambda x: probs_outcome[x])
            results.append(result)
        return np.array(results)

# Train Naive Bayes
nb_clf = NaiveBayes()
nb_clf.fit(X, y)

# Display Training Accuracy
train_accuracy = accuracy_score(y, nb_clf.predict(X))
print(f"\n=== Training Accuracy ===\nTrain Accuracy: {train_accuracy}%")

# Test a sample query
query = pd.DataFrame([['Sunny','Hot','High','Weak']], columns=X.columns)
pred_query = nb_clf.predict(query)
print("\n=== Query Prediction ===")
print(query.to_string(index=False))
print(f"Predicted Play Tennis: {pred_query[0]}")

# Display class priors
print("\n=== Class Priors (P(Play_Tennis)) ===")
for cls, prob in nb_clf.class_priors.items():
    print(f"{cls}: {prob:.2f}")

# Display feature likelihoods for 'Yes' and 'No'
print("\n=== Feature Likelihoods P(feature|class) ===")
for feature in nb_clf.features:
    print(f"\nFeature: {feature}")
    for key, value in nb_clf.likelihoods[feature].items():
        print(f"{key}: {value:.2f}")

# After training and displaying likelihoods
print("\n=== Predict Posterior for User Input ===")

# Ask user for input
user_input = {}
for feature in X.columns:
    user_value = input(f"Enter value for {feature} (options: {', '.join(df[feature].unique())}): ")
    user_input[feature] = user_value

# Convert user input to DataFrame
query_df = pd.DataFrame([user_input])

# Predict class using Naive Bayes
predicted_class = nb_clf.predict(query_df)[0]

# Calculate posterior probability P(class|feature)
probs_outcome = {}
for outcome in np.unique(y):
    prior = nb_clf.class_priors[outcome]
    likelihood = 1
    for feat, feat_val in zip(nb_clf.features, query_df.iloc[0]):
        likelihood *= nb_clf.likelihoods[feat][feat_val + '_' + outcome]
    posterior = likelihood * prior
    probs_outcome[outcome] = posterior

# Display results
print("\n--- Posterior Probabilities ---")
for cls, prob in probs_outcome.items():
    print(f"P({cls} | features) = {prob:.4f}")

print(f"\nPredicted Class: {predicted_class}")
