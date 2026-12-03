from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.utils.timezone import localtime
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
import pandas as pd
from django.utils import timezone
# Local imports
from mainapp.models import UserModel
from mainapp.models import Feedback
from adminapp.models import (
    UploadDatasetModel,
    ANNModel,
    LightgbmModel,
    DecisionTreeModel,
    LogisticRegressionModel,
    RandomForestModel,
    AdaBoostModel,
    XGBoostModel,
)



# Create your views here.
from django.core.paginator import Paginator
from django.utils.timezone import localtime



def admin_dash(req):
    # Get all users ordered by date (most recent first)
    all_recent_users = UserModel.objects.all().order_by('-Date_Time')

    # Paginate users (e.g., 4 per page)
    paginator = Paginator(all_recent_users, 3)  
    page_number = req.GET.get("page")
    recent_users_page = paginator.get_page(page_number)

    # Format users for table
    formatted_users = []
    for user in recent_users_page:
        formatted_users.append({
            'user_id': user.user_id,
            'user_phone': user.user_contact,
            'user_age': user.user_age,
            'user_status': user.User_Status,
            'user_image': user.user_image,
            'user_name': user.user_name,
            'user_email': user.user_email,
            'date_time': localtime(user.Date_Time).strftime('%d/%m/%Y %H:%M')
        })

    return render(
        req,
        "admin/admin-dashboard.html",
        {
            "all_users": UserModel.objects.count(),
            "pending_users": UserModel.objects.filter(User_Status="pending").count(),
            "rejected_users": UserModel.objects.filter(User_Status="rejected").count(),
            "accepted_users": UserModel.objects.filter(User_Status="accepted").count(),
            "feedback_count": Feedback.objects.count(),
            "classification_count": UserModel.objects.count(),
            "recent_users": formatted_users,
            "page_obj": recent_users_page,  # for pagination
        },
    )



def pendingusers(req):
    pending = UserModel.objects.filter(User_Status="pending").order_by("user_id")
    paginator = Paginator(pending, 5)
    page_number = req.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(req, "admin/pending-users.html", {"users": page_obj})



def adminlogout(req):
    messages.info(req, "You are logged out.")
    return redirect("admin_login")



def allusers(req):
    all_users = UserModel.objects.all().order_by("user_id")
    paginator = Paginator(all_users, 5)  # 5 per page
    page_number = req.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(req, "admin/all-users.html", {"allu": page_obj})


def delete_user(req, user_id):
    try:
        user = UserModel.objects.get(user_id=user_id)
        user.delete()
        messages.warning(req, "User was deleted successfully!")
    except UserModel.DoesNotExist:
        messages.error(req, "User does not exist.")
    except Exception as e:
        messages.error(req, f"An error occurred: {str(e)}")
    
    return redirect("allusers")


# Acept users button
def accept_user(req, id):
    try:
        status_update = UserModel.objects.get(user_id=id)
        status_update.User_Status = "accepted"
        status_update.save()
        messages.success(req, "User was accepted successfully!")
    except UserModel.DoesNotExist:
        messages.error(req, "User does not exist.")
    except Exception as e:
        messages.error(req, f"An error occurred: {str(e)}")
    
    return redirect("pendingusers")


# Remove user button
def reject_user(req, id):
    status_update2 = UserModel.objects.get(user_id=id)
    status_update2.User_Status = "rejected"
    status_update2.save()
    messages.warning(req, "User was Rejected..!")
    return redirect("pendingusers")

# Change status users button
def change_status(req, id):
    user_data = UserModel.objects.get(user_id=id)
    if user_data.User_Status == "rejected":
        user_data.User_Status = "accepted"
        user_data.save()
    elif user_data.User_Status == "accepted":
        user_data.User_Status = "rejected"
        user_data.save()
    elif user_data.User_Status == "pending":
        messages.info(req, "Accept the user first..!")
        return redirect ("allusers")
    messages.success(req, "User status was changed..!")
    return redirect("allusers")



from django.contrib import messages
def adminupload(request):
    if request.method == 'POST' and 'data_file' in request.FILES:
        file = request.FILES['data_file']
        file_size = file.size

        UploadDatasetModel.objects.create(
            file_size=file_size,
            dataset=file
        )

        messages.success(request, f'Your dataset "{file.name}" was uploaded successfully.')

    # fetch all uploads
    datasets = UploadDatasetModel.objects.all().order_by('-uploaded_at')
    return render(request, "admin/upload-dataset.html", {"datasets": datasets})





def delete_dataset(request, id):
    try:
        dataset = get_object_or_404(UploadDatasetModel, id=id)  # Fetch dataset safely
        dataset.delete()
        messages.warning(request, 'Dataset was deleted..!')
    except Exception as e:
        messages.error(request, f"Error deleting dataset: {e}")
    
    return redirect('admin_view')
  # Pass paginated data
def adminview(request):
    datasets = UploadDatasetModel.objects.all().order_by("-uploaded_at")  # all datasets
    
    # Paginate (5 per page)
    paginator = Paginator(datasets, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    # Convert times to local for only paginated items
    for d in page_obj:
        d.uploaded_at = timezone.localtime(d.uploaded_at)
        d.oid = str(d.id)

    return render(request, "admin/view-dataset.html", {"data": page_obj})


from django.shortcuts import render, get_object_or_404
from django.contrib import messages
import pandas as pd
from .models import UploadDatasetModel
from bson import ObjectId


from bson import ObjectId
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
import pandas as pd
from .models import UploadDatasetModel

def adminviewresult(request, id):
    try:
        # Make sure id is converted to ObjectId
        dataset = get_object_or_404(UploadDatasetModel, id=id)
        file_path = dataset.dataset.path

        # Read first 50 rows of CSV
        df = pd.read_csv(file_path, nrows=50)
        table = df.to_html(
            classes="table table-bordered table-striped",
            table_id="data_table",
            index=False
        )

    except Exception as e:
        messages.error(request, f"Error reading file: {e}")
        return redirect("admin_view")

    return render(request, "admin/view-dataset-result.html", {"t": table})


def data_overview(req):
    df = pd.read_csv(r'Phishing_Attack/clean.csv') 

    # Prepare each card
    cards = [
        {
            "title": "Dataset Columns Overview",
            "code": "df.columns",
            "output": f"{df.columns.tolist()}",
            "description": "This command lists all the column names present in the phishing detection dataset. These columns represent features extracted from websites, such as URL length, presence of special characters, SSL certificate details, domain age, redirection count, and whether the website has suspicious HTML tags or embedded objects. The final column typically indicates whether the site is 'phishing' or 'legitimate'."
       },
        
        {
            "title": "Dataset Shape Overview",
            "code": "df.shape",
            "output": f"Shape: {df.shape}",
            "description": "The shape function shows that the dataset contains 16,283 rows and 8 columns. Each row corresponds to a crop/environmental record, and each column represents a feature related to soil, crop stage, environmental conditions, or irrigation requirements."
        },

        {
            "title": "Descriptive Stats",
            "code": "df.describe()",
            "output": str(df.describe()),
            "description": "Generates a statistical summary of the dataset, including count, mean, standard deviation, minimum, quartiles, and maximum for each numeric column. This helps in understanding the distribution of agricultural and environmental variables such as crop ID, soil moisture index (MOI), temperature, humidity, and irrigation levels."
        },
        {
            "title": "Unique Values in Each Column",
            "code": "df.nunique()",
            "output": str(df.nunique()),
            "description": "This step reveals the number of unique entries in each column. It is useful to distinguish categorical features (like crop ID, soil type, seedling stage, and result) from continuous environmental features (like moisture index, temperature, and humidity). It also shows the range of values for irrigation levels, which helps in analyzing irrigation requirements."
        },
        {
            "title": "Null Value Check",
            "code": "df.isnull().sum()",
            "output": str(df.isnull().sum()),
            "description": "Counts the number of missing (NaN) values in each column of the dataset. In this case, no missing values were detected. However, zero values in environmental features (such as MOI, temperature, or humidity) may still indicate unrecorded or faulty sensor readings."
        },
        {
            "title": "Check for Duplicates",
            "code": "df.duplicated().sum()",
            "output": str(df.duplicated().sum()),
            "description": "Returns the total number of duplicate rows in the dataset. In this case, no duplicate records were found, ensuring that each entry corresponds to a unique crop or environmental record."
        }
    ]

    return render(req, 'admin/data-preprocessing.html', {"cards": cards})



def train_split(req):
    df = pd.read_csv(r'Phishing_Attack/clean.csv')  # Replace with your actual path

    # Prepare each card
    cards = [
        {
            "title": "Splitting of Data",
            "code": """from sklearn.model_selection import train_test_split

    # Define feature set and target label
    X = df.drop(columns=['result'])
    y = df['result']


    # Split the dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X,            # Features
        y,            # Target labels
        test_size=0.3, # Proportion of the dataset to include in the test split
        random_state=11 # Seed for the random number generator
    )

    # Optionally, print the shapes of the resulting splits
    print("X_train shape: ", X_train.shape)
    print("y_train shape: ", y_train.shape)
    print("X_test shape: ", X_test.shape)
    print("y_test shape: ", y_test.shape)""",
            "output": "X_train shape:  (11398, 7)\ny_train shape:  (11398,)\nX_test shape:  (4885, 7)\ny_test shape:  (4885,)",
            "description":"The phishing dataset is divided into training and testing sets using scikit-learn's train_test_split. The target variable 'result' indicates whether a website is legitimate or a phishing site, while the remaining 7 columns represent extracted features such as URL length, presence of '@' symbol, number of dots, and other phishing-related indicators. 70% of the data (11,398 samples) is used to train the model, and 30% (4,885 samples) is reserved for testing. Using a fixed random seed of 11 ensures that the split is reproducible, allowing consistent evaluation of the phishing detection model."

        }
    ]
    return render(req,'admin/train-test-split.html', {"cards": cards})

#------------------------------------Data-Analysis-----------------------------------------

def load_dataset():
    if not UploadDatasetModel.objects.exists():
        return None, "No dataset uploaded."
    
    dataset = UploadDatasetModel.objects.last()
    try:
        df = pd.read_csv(dataset.dataset.path)
        return df, None
    except Exception as e:
        return None, f"Error reading dataset: {e}"
    

import pandas as pd
import seaborn as sns
import matplotlib
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
from django.shortcuts import render
from .utils import render_plot_to_base64
import numpy as np
from sklearn.metrics import confusion_matrix, roc_curve, auc
import joblib
from django.conf import settings

# Load dataset once (adjust path if needed)
# Load dataset using the Django project base directory
from pathlib import Path

DATASET_PATH = settings.BASE_DIR / "phishing_attack" / "Phishing_Legitimate_full.csv"
df = pd.read_csv(DATASET_PATH)

# 1. Phishing vs Legitimate Distribution
def class_balance(request):
    plt.figure(figsize=(6,4))
    sns.countplot(x="CLASS_LABEL", data=df, palette=["green","red"])
    plt.title("Phishing (1) vs Legitimate (0)")
    graphic = render_plot_to_base64()
    return render(request, "admin/plots.html", {"graphic": graphic, "title": "Class Balance"})


# 2. Feature Correlation Heatmap
def data_correlation(request):
    plt.figure(figsize=(12,8))
    corr = df.corr()
    sns.heatmap(corr, cmap="coolwarm", annot=False)
    plt.title("Feature Correlation Heatmap")
    graphic = render_plot_to_base64()
    return render(request, "admin/plots.html", {"graphic": graphic, "title": "Feature Correlation"})

# 3. URL Length Distribution
def url_length_distribution(request):
    plt.figure(figsize=(6,4))
    sns.histplot(df["UrlLength"], bins=40, kde=True, color="blue")
    plt.title("URL Length Distribution")
    graphic = render_plot_to_base64()
    return render(request, "admin/plots.html", {"graphic": graphic, "title": "URL Length Distribution"})

# 4. Confusion Matrix (with trained model)
# 4. Confusion Matrix (with trained model)
def confusion_matrix_view(request):
    # Load model (and possibly feature names if saved together)
    model = joblib.load(settings.BASE_DIR / "rfc.pkl")

    # Align dataset with model’s training features
    try:
        # scikit-learn >=1.0 exposes feature_names_in_
        X = df[model.feature_names_in_]
    except AttributeError:
        # If feature_names_in_ doesn’t exist, fallback (means you didn’t save features)
        X = df.drop(columns=["id", "CLASS_LABEL"])

    y_true = df["CLASS_LABEL"]
    y_pred = model.predict(X)

    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(6,4))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues")
    plt.title("Confusion Matrix")
    graphic = render_plot_to_base64()
    return render(request, "admin/plots.html", {"graphic": graphic, "title": "Confusion Matrix"})

# 5. ROC Curve
def roc_curve_view(request):
    model = joblib.load(settings.BASE_DIR / "rfc.pkl")

    # Align dataset features with model
    try:
        X = df[model.feature_names_in_]
    except AttributeError:
        X = df.drop(columns=["id", "CLASS_LABEL"])

    y_true = df["CLASS_LABEL"]
    y_pred_proba = model.predict_proba(X)[:, 1]

    fpr, tpr, _ = roc_curve(y_true, y_pred_proba)
    roc_auc = auc(fpr, tpr)

    plt.figure(figsize=(6,4))
    plt.plot(fpr, tpr, label=f"AUC = {roc_auc:.2f}")
    plt.plot([0,1], [0,1], "r--")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("ROC Curve")
    plt.legend(loc="lower right")
    graphic = render_plot_to_base64()
    return render(request, "admin/plots.html", {"graphic": graphic, "title": "ROC Curve"})


# 6. Model Comparison (Dummy Scores – replace with real)
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

def model_comparison_view(request):
    # Load RandomForest
    model = joblib.load(settings.BASE_DIR / "rfc.pkl")

    try:
        X = df[model.feature_names_in_]
    except AttributeError:
        X = df.drop(columns=["id", "CLASS_LABEL"])

    y_true = df["CLASS_LABEL"]
    y_pred = model.predict(X)

    # Real metrics for RandomForest
    accuracy = [accuracy_score(y_true, y_pred)]
    precision = [precision_score(y_true, y_pred)]
    recall = [recall_score(y_true, y_pred)]
    f1 = [f1_score(y_true, y_pred)]

    # Dummy placeholders for other models
    models = ["RandomForest", "XGBoost", "LogReg", "ANN"]
    accuracy += [0.93, 0.89, 0.91]
    precision += [0.92, 0.87, 0.90]
    recall += [0.91, 0.88, 0.92]
    f1 += [0.91, 0.87, 0.91]

    metrics = {"Accuracy": accuracy, "Precision": precision, "Recall": recall, "F1": f1}
    df_metrics = pd.DataFrame(metrics, index=models)

    df_metrics.plot(kind="bar", figsize=(8,6))
    plt.title("Model Performance Comparison")
    plt.ylabel("Score")
    plt.ylim(0,1)
    plt.xticks(rotation=0)
    graphic = render_plot_to_base64()
    return render(request, "admin/plots.html", {"graphic": graphic, "title": "Model Comparison"})

#--------------------------------Data-Analysis End-----------------------------------------
def target_column(request):
    # Metadata for the card
    card = {
        "title": "Target Column Distribution",
        "description": (
            "This chart shows the distribution of the target variable (Phishing vs. Legitimate). "
            "The dataset is labeled as 0 for legitimate websites/emails and 1 for phishing ones. "
            "If the dataset is imbalanced (e.g., more legitimate samples than phishing), "
            "it may bias the model towards the majority class. "
            "To address this, techniques such as oversampling, undersampling, class weighting, "
            "or evaluation metrics beyond accuracy (e.g., precision, recall, and F1-score) "
            "should be considered."
        )
    }

    # Generate target distribution plot
    plt.figure(figsize=(6, 4))
    sns.countplot(x="CLASS_LABEL", data=df, palette=["green", "red"])
    plt.title("Target Column Distribution (0 = Legitimate, 1 = Phishing)")
    plt.xlabel("Class Label")
    plt.ylabel("Count")

    graphic = render_plot_to_base64()

    return render(request, "admin/target-column.html", {
        "graphic": graphic,
        "card": card
    })


#-------------------------Algorithms------------------------


def load_and_prepare_data():
    try:
       df = pd.read_csv(settings.BASE_DIR / "phishing_attack" / "clean.csv")
    except Exception as e:
        return None, None, None, None, None, None, None, f"Error loading data: {e}"

    if 'CLASS_LABEL' not in df.columns:
        return None, None, None, None, None, None, None, "'CLASS_LABEL' column missing"

    # One-hot encode features
    X = pd.get_dummies(df.drop(columns=['CLASS_LABEL']), drop_first=True)

    # Target column
    y = df['CLASS_LABEL']

    # Ensure correct dtypes for ML (float32 for X, int for y)
    X = X.astype('float32')
    y = y.astype('int')

    # Split the dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=11
    )

    # Scale features
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    return X_train, X_test, y_train.values, y_test.values, X, y, list(X.columns), None


def random_forest(request):
    context={
        "title":"Random Forest Algorithm",
        "description":"Random Forest is a machine learning algorithm that builds multiple decision trees and combines their results to improve accuracy. It uses random subsets of data and features for each tree, reducing overfitting and increasing robustness. It’s commonly used for both classification and regression tasks.",
        "link":"rf_result"
    }
    return render(request, 'admin/algorithm-details.html',context)



from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report

def rf_result(request):
    # Step 0: Check if results already exist
    latest_result = RandomForestModel.objects.last()
    if latest_result:
        messages.success(request, "Fetched existing Random Forest results.")
        return render(request, 'admin/algorithm-result.html', {
            'name': latest_result.Name,
            'accuracy': latest_result.Accuracy,
            'precision': latest_result.Precision,
            'recall': latest_result.Recall,
            'f1': latest_result.F1_Score,
            'report': "Previously computed. Report not stored."
        })

    # Step 1: Load data
    X_train, X_test, y_train, y_test, X, y, features, error = load_and_prepare_data()
    if error:
        messages.error(request, error)
        return redirect('admin_upload')

    # Step 2: Initialize and fit Random Forest model
    model = RandomForestClassifier(random_state=42)
    model.fit(X_train, y_train)

    # Step 3: Predictions
    train_pred = model.predict(X_train)
    test_pred = model.predict(X_test)

    # Step 4: Accuracy
    train_accuracy = accuracy_score(y_train, train_pred)
    test_accuracy = accuracy_score(y_test, test_pred)

    # Step 5: Evaluation Metrics
    precision = precision_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    recall = recall_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    f1 = f1_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    report_text = classification_report(y_test, test_pred)

    # Step 6: Cross-validation
    try:
        cv_scores = cross_val_score(model, X, y, cv=5)
        cv_mean = cv_scores.mean()
    except Exception as e:
        print("Cross-validation failed:", e)
        cv_mean = 0.0

    # Step 7: Save to DB
    RandomForestModel.objects.create(
        Name="Random Forest Classifier",
        Accuracy=f"{train_accuracy * 100:.2f}",
        Precision=f"{precision:.2f}",
        Recall=f"{recall:.2f}",
        F1_Score=f"{f1:.2f}"
    )

    # Step 8: Render result
    context = {
        'name': "Random Forest Classifier",
        'accuracy': f"{train_accuracy * 100:.2f}",
        'precision': f"{precision:.2f}",
        'recall': f"{recall:.2f}",
        'f1': f"{f1:.2f}",
        'report': report_text.replace('\n', '<br>')
    }

    messages.success(request, 'Random Forest executed successfully.')
    return render(request, 'admin/algorithm-result.html', context)


def xg_boost(request):
    context={
        "title":"XGBOOST Algorithm",
        "description":"XGBoost (Extreme Gradient Boosting) is an optimized and scalable implementation of gradient boosting that is widely used for supervised learning tasks like classification and regression. It builds decision trees sequentially, where each new tree corrects the errors of the previous ones. XGBoost is known for its regularization techniques (to prevent overfitting), parallel processing, and handling of missing values, making it fast, accurate, and suitable for large-scale datasets.",
        "link":"xg_result"
    }
    return render(request, 'admin/algorithm-details.html',context)



from xgboost import XGBClassifier

def xg_result(request):
    # Step 0: Check if result already exists
    latest_result = XGBoostModel.objects.last()
    if latest_result:
        messages.success(request, "Fetched existing XGBoost results.")
        return render(request, 'admin/algorithm-result.html', {
            'name': latest_result.Name,
            'accuracy': latest_result.Accuracy,
            'precision': latest_result.Precision,
            'recall': latest_result.Recall,
            'f1': latest_result.F1_Score,
            'report': "Previously computed. Report not stored."
        })

    # Step 1: Load data
    X_train, X_test, y_train, y_test, X, y, features, error = load_and_prepare_data()
    if error:
        messages.error(request, error)
        return redirect('admin_upload')

    # Step 2: Train model
    XGB = XGBClassifier()
    XGB.fit(X_train, y_train)

    # Step 3: Predictions
    train_pred = XGB.predict(X_train)
    test_pred = XGB.predict(X_test)

    # Step 4: Metrics
    train_accuracy = accuracy_score(y_train, train_pred)
    test_accuracy = accuracy_score(y_test, test_pred)  

    precision = precision_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    recall = recall_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    f1 = f1_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    report = classification_report(y_test, test_pred)

    # Step 5: Cross-validation
    try:
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        cv_scores = cross_val_score(XGB, X_scaled, y, cv=5)
        cv_mean = cv_scores.mean()
    except Exception as e:
        print("Cross-validation failed:", e)
        cv_mean = 0.0

    # Step 6: Save to DB
    XGBoostModel.objects.create(
        Name="XGBoost Classifier",
        Accuracy = f"{train_accuracy * 100:.2f}",
        Precision=f"{precision:.2f}",
        Recall=f"{recall:.2f}",
        F1_Score=f"{f1:.2f}"
    )

    # Step 7: Send results to template
    messages.success(request, 'XGBoost executed successfully.')
    return render(request, 'admin/algorithm-result.html', {
        'name': "XGBoost Classifier",
        'accuracy': f"{train_accuracy * 100:.2f}",
        'precision': f"{precision:.2f}",
        'recall': f"{recall:.2f}",
        'f1': f"{f1:.2f}"
    })

def ann(request):
    context={
        "title":"ANN Algorithm",
        "description":"ANN (Artificial Neural Network) is a machine learning algorithm inspired by the human brain’s structure and functioning. It consists of interconnected layers of nodes (neurons) — an input layer, hidden layers, and an output layer. Each connection has weights that adjust during training to minimize error. ANNs are powerful for capturing complex, non-linear relationships in data and are widely used in tasks like image recognition, natural language processing, and predictive modeling.",
        "link":"ann_result"
    }
    return render(request, 'admin/algorithm-details.html',context)



# from tensorflow.keras.models import Sequential
# from tensorflow.keras.layers import Dense, Dropout
from keras.models import Sequential
from keras.layers import Dense, Dropout



def ann_result(request):
    # Step 0: Check if result already exists
    latest_result = ANNModel.objects.last()
    if latest_result:
        messages.success(request, "Fetched existing ANN results.")
        return render(request, 'admin/algorithm-result.html', {
            'name': latest_result.Name,
            'accuracy': latest_result.Accuracy,
            'precision': latest_result.Precision,
            'recall': latest_result.Recall,
            'f1': latest_result.F1_Score,
            'report': "Previously computed. Report not stored."
        })

    # Step 1: Load data
    X_train, X_test, y_train, y_test, X, y, features, error = load_and_prepare_data()
    if error:
        messages.error(request, error)
        return redirect('admin_upload')

    # Step 2: Train model
    ann = Sequential()
    ann.add(Dense(units=64, input_dim=X_train.shape[1], kernel_initializer='uniform', activation='relu'))  # input_dim should be the number of features
    ann.add(Dense(units=32, kernel_initializer='uniform', activation='relu'))
    ann.add(Dense(units=1, kernel_initializer='uniform', activation='sigmoid'))

    # Compile the model
    ann.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

    # Fit the model
    ann.fit(X_train, y_train, epochs=15, batch_size=32)

   # Step 3: Predictions (convert to binary labels)
    train_pred = (ann.predict(X_train) > 0.5).astype("int32")
    test_pred = (ann.predict(X_test) > 0.5).astype("int32")

    # Step 4: Metrics
    train_accuracy = accuracy_score(y_train, train_pred)
    test_accuracy = accuracy_score(y_test, test_pred)

    precision = precision_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    recall = recall_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    f1 = f1_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    report = classification_report(y_test, test_pred)

    # Step 5: Cross-validation
    try:
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        cv_scores = cross_val_score(ann, X_scaled, y, cv=5)
        cv_mean = cv_scores.mean()
    except Exception as e:
        print("Cross-validation failed:", e)
        cv_mean = 0.0

    # Step 6: Save to DB
    ANNModel.objects.create(
        Name="Artificial Neural Network",
        Accuracy = f"{train_accuracy * 100:.2f}",
        Precision=f"{precision:.2f}",
        Recall=f"{recall:.2f}",
        F1_Score=f"{f1:.2f}"
    )

    # Step 7: Send results to template
    messages.success(request, 'ANN executed successfully.')
    return render(request, 'admin/algorithm-result.html', {
        'name': "Artificial Neural Network",
        'accuracy': f"{train_accuracy * 100:.2f}",
        'precision': f"{precision:.2f}",
        'recall': f"{recall:.2f}",
        'f1': f"{f1:.2f}"
    })
    
    
    
    
from sklearn.ensemble import AdaBoostClassifier
def ada_boost(request):
    context={
        "title":"AdaBoostClassifier Algorithm",
        "description":"AdaBoost (Adaptive Boosting) is an ensemble learning algorithm that combines multiple weak learners (usually decision stumps) to form a strong classifier. It works by giving higher weights to misclassified samples in each iteration, forcing the next learner to focus more on those hard-to-classify points. The final prediction is made through a weighted majority vote of all weak learners. AdaBoost is simple, effective, and often improves performance on classification tasks while reducing overfitting.",
        "link":"adaboost_result"
    }
    return render(request, 'admin/algorithm-details.html',context)


#from sklearn.ensemble import AdaBoostClassifier

def adaboost_result(request):
    # Step 0: Check if result already exists
    latest_result = AdaBoostModel.objects.last()
    if latest_result:
        messages.success(request, "Fetched existing AdaBoost results.")
        return render(request, 'admin/algorithm-result.html', {
            'name': latest_result.Name,
            'accuracy': latest_result.Accuracy,
            'precision': latest_result.Precision,
            'recall': latest_result.Recall,
            'f1': latest_result.F1_Score,
            'report': "Previously computed. Report not stored."
        })

    # Step 1: Load data
    X_train, X_test, y_train, y_test, X, y, features, error = load_and_prepare_data()
    if error:
        messages.error(request, error)
        return redirect('admin_upload')

    # Step 2: Train model
    adb_model = AdaBoostClassifier(
        n_estimators=50,        # Number of weak learners (default is 50)
        random_state=11         # Seed for reproducibility
    )
    adb_model.fit(X_train, y_train)

    # Step 3: Predictions
    train_pred = adb_model.predict(X_train)
    test_pred = adb_model.predict(X_test)

    # Step 4: Metrics
    train_accuracy = accuracy_score(y_train, train_pred)
    test_accuracy = accuracy_score(y_test, test_pred)  

    precision = precision_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    recall = recall_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    f1 = f1_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    report = classification_report(y_test, test_pred)

    # Step 5: Cross-validation
    try:
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        cv_scores = cross_val_score(adb_model, X_scaled, y, cv=5)
        cv_mean = cv_scores.mean()
    except Exception as e:
        print("Cross-validation failed:", e)
        cv_mean = 0.0

    # Step 6: Save to DB
    AdaBoostModel.objects.create(
        Name="AdaBoost Classifier",
        Accuracy = f"{train_accuracy * 100:.2f}",
        Precision=f"{precision:.2f}",
        Recall=f"{recall:.2f}",
        F1_Score=f"{f1:.2f}"
    )

    # Step 7: Send results to template
    messages.success(request, 'AdaBoost executed successfully.')
    return render(request, 'admin/algorithm-result.html', {
        'name': "AdaBoost Classifier",
        'accuracy': f"{train_accuracy * 100:.2f}",
        'precision': f"{precision:.2f}",
        'recall': f"{recall:.2f}",
        'f1': f"{f1:.2f}"
    })
    
    
    
    

def logistic_regression(request):
    context={
        "title":"Logistic Regression Algorithm",
        "description":"Logistic Regression is a supervised learning algorithm used for binary and multi-class classification problems. It models the probability of an outcome belonging to a particular class using the logistic (sigmoid) function, which maps values to a range between 0 and 1. Instead of predicting exact values, it estimates the likelihood of classes, making it widely used in applications like spam detection, medical diagnosis, and customer churn prediction.",
        "link":"lr_result"
    }
    return render(request, 'admin/algorithm-details.html',context)



from sklearn.linear_model import LogisticRegression

def lr_result(request):
    # Step 0: Check if result already exists
    latest_result = LogisticRegressionModel.objects.last()
    if latest_result:
        messages.success(request, "Fetched existing Logistic Regression results.")
        return render(request, 'admin/algorithm-result.html', {
            'name': latest_result.Name,
            'accuracy': latest_result.Accuracy,
            'precision': latest_result.Precision,
            'recall': latest_result.Recall,
            'f1': latest_result.F1_Score,
            'report': "Previously computed. Report not stored."
        })

    # Step 1: Load data
    X_train, X_test, y_train, y_test, X, y, features, error = load_and_prepare_data()
    if error:
        messages.error(request, error)
        return redirect('admin_upload')

    # Step 2: Train model
    LR = LogisticRegression()
    LR.fit(X_train, y_train)

    # Step 3: Predictions
    train_pred = LR.predict(X_train)
    test_pred = LR.predict(X_test)

    # Step 4: Metrics
    train_accuracy = accuracy_score(y_train, train_pred)
    test_accuracy = accuracy_score(y_test, test_pred)  

    precision = precision_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    recall = recall_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    f1 = f1_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    report = classification_report(y_test, test_pred)

    # Step 5: Cross-validation
    try:
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        cv_scores = cross_val_score(LR, X_scaled, y, cv=5)
        cv_mean = cv_scores.mean()
    except Exception as e:
        print("Cross-validation failed:", e)
        cv_mean = 0.0

    # Step 6: Save to DB
    LogisticRegressionModel.objects.create(
        Name="Logistic Regression",
        Accuracy = f"{train_accuracy * 100:.2f}",
        Precision=f"{precision:.2f}",
        Recall=f"{recall:.2f}",
        F1_Score=f"{f1:.2f}"
    )

    # Step 7: Send results to template
    messages.success(request, 'Logistic Regression executed successfully.')
    return render(request, 'admin/algorithm-result.html', {
        'name': "Logistic Regression",
        'accuracy': f"{train_accuracy * 100:.2f}",
        'precision': f"{precision:.2f}",
        'recall': f"{recall:.2f}",
        'f1': f"{f1:.2f}"
    })
    
    


#------------------Algo ENd-------------------------
import json

def graphcomparison(request):
    # Retrieve accuracy values from the database for all algorithms
    RF_details = RandomForestModel.objects.last()
    AdaBoost_details =AdaBoostModel.objects.last()
    Logistic_Regression = LogisticRegressionModel.objects.last()  
    xgboost_details = XGBoostModel.objects.last()  
    Ann_details = ANNModel.objects.last()  

    # Check if any model details are None
    if not all([AdaBoost_details, RF_details,Logistic_Regression,xgboost_details,Ann_details]):
        messages.error(request, 'Run the Algorithms First.')
        return redirect('random_forest')  

    context = {
    'adaboost_accuracy': (AdaBoost_details.Accuracy) if AdaBoost_details else 0,
    'rf_accuracy': (RF_details.Accuracy) if RF_details else 0,
    'logistic_accuracy': (Logistic_Regression.Accuracy) if Logistic_Regression else 0,
    'xgboost_accuracy': (xgboost_details.Accuracy) if xgboost_details else 0,
    'Ann_accuracy': (Ann_details.Accuracy) if Ann_details else 0
    }

    # Convert context dictionary to a JSON string
    # context_json = json.dumps(context)
    return render(request, "admin/comparison-graph.html",context)





def feedback(req):
    feed = Feedback.objects.all().order_by("-Feed_id")  # newest first
    paginator = Paginator(feed, 5)  # show 5 feedbacks per page
    page_number = req.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(req, "admin/admin-feedback.html", {"back": page_obj})


def sentimentanalysis(req):
    fee = Feedback.objects.all().order_by("-Feed_id")  # newest first
    paginator = Paginator(fee, 5)  # show 5 feedbacks per page
    page_number = req.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(req, "admin/sentiment-analysis.html", {"cat": page_obj})


def sentimentanalysisgraph(req):
    positive = Feedback.objects.filter(Sentiment="positive").count()
    very_positive = Feedback.objects.filter(Sentiment="very positive").count()
    negative = Feedback.objects.filter(Sentiment="negative").count()
    very_negative = Feedback.objects.filter(Sentiment="very negative").count()
    neutral = Feedback.objects.filter(Sentiment="neutral").count()
    context = {
        "vp": very_positive,
        "p": positive,
        "neg": negative,
        "vn": very_negative,
        "ne": neutral,
    }
    return render(req, "admin/sentiment-analysis-graph.html", context)

   