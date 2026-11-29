from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_auc_score,
    average_precision_score
)


def evaluate_model(y_test, y_pred, y_prob):

    print("\nModel Evaluation Results:")

    print("Accuracy:", accuracy_score(y_test, y_pred))

    print("Precision:", precision_score(
        y_test, y_pred, zero_division=0
    ))

    print("Recall:", recall_score(y_test, y_pred))

    print("F1 Score:", f1_score(y_test, y_pred))

    print("ROC-AUC:", roc_auc_score(y_test, y_prob))

    print("Average Precision:", average_precision_score(
        y_test, y_prob
    ))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    print("\nClassification Report:")
    print(classification_report(
        y_test, y_pred, zero_division=0
    ))