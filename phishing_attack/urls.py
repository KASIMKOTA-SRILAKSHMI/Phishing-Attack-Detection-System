from django.contrib import admin
from django.urls import path
from mainapp import views as main_views
from userapp import views as user_views
from adminapp import views as admin_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # Main pages
    path('', main_views.index_view, name="index"),   # default home page
    path('index', main_views.index_view, name="index"),
    path('about', main_views.about_view, name="about"),
    path('admin_login', main_views.adminlogin_view, name="admin_login"),
    path('login', main_views.login_view, name="login"),
    path('contact', main_views.contact_view, name="contact"),
    path('register', main_views.register_view, name="register"),
    path("otp_verify/<str:email>/", main_views.otp_verify, name="otp_verify"),

    # User module
    path('user-profile/', user_views.profile_view, name="profile"),
    path("edit-profile/", user_views.edit_profile_view, name="edit_profile"),
    path('user-dashboard/', user_views.user_dashboard, name="user-dashboard"),
    path("logout/", user_views.user_logout, name="logout"),
    path("detection/", user_views.detection_view, name="detection"),
    path("detection-details/", user_views.detection_details_view, name="detection_details"),

    path("feedback/", user_views.user_feedback, name="feedback"),

    # Admin module
    path("admin-dashboard", admin_views.admin_dash, name="admin_dash"),
    path("all-users", admin_views.allusers, name="allusers"),
    path("pending-users", admin_views.pendingusers, name="pendingusers"),
    path('delete-user/<int:user_id>/', admin_views.delete_user, name='delete_user'),
    path('accept-user/<int:id>', admin_views.accept_user, name='accept_user'),
    path('reject-user/<int:id>', admin_views.reject_user, name='reject'),
    path('change-status/<int:id>', admin_views.change_status, name='change_status'),
    path('admin-logout', admin_views.adminlogout, name='adminlogout'),

    # Dataset
    path("admin-upload", admin_views.adminupload, name="admin_upload"),
    path("admin-view", admin_views.adminview, name="admin_view"),
    path("admin-view-result/<str:id>/", admin_views.adminviewresult, name="admin_view_result"),
    path("delete-dataset/<str:id>/", admin_views.delete_dataset, name="delete_dataset"),


    # Data Preprocessing
    path("dataset-overview", admin_views.data_overview, name="data_overview"),
    path("train-test-split", admin_views.train_split, name="train_split"),

    # EDA
    path("eda/class-balance/", admin_views.class_balance, name="class_balance"),

    path("eda/data-correlation/", admin_views.data_correlation, name="data_correlation"),
    path("eda/url-length/", admin_views.url_length_distribution, name="url_length_distribution"),

    path("ml/confusion-matrix/", admin_views.confusion_matrix_view, name="confusion_matrix"),
    path("ml/roc-curve/", admin_views.roc_curve_view, name="roc_curve"),
    path("ml/model-comparison/", admin_views.model_comparison_view, name="model_comparison"),

    # Target Column
    path("target-column", admin_views.target_column, name="target_column"),

    # Algorithms + Results
    path("random-forest", admin_views.random_forest, name="random_forest"),
    path("xg-boost", admin_views.xg_boost, name="xg_boost"),
    path("ann", admin_views.ann, name="ann"),
    path("ada-boost", admin_views.ada_boost, name="ada_boost"),
    path("logistic-regression", admin_views.logistic_regression, name="logistic_regression"),

    path("random-forest-result", admin_views.rf_result, name="rf_result"),
    
    path("xgboost-result", admin_views.xg_result, name="xg_result"),

    path("ann-result", admin_views.ann_result, name="ann_result"),
    path("adaboost-result", admin_views.adaboost_result, name="adaboost_result"),
    path("logistic-regression-result", admin_views.lr_result, name="lr_result"),

    # Graphs
    path("comparison-graph", admin_views.graphcomparison, name="comparison_graph"),

    # Feedback
    path('admin-feedback', admin_views.feedback, name="admin_feedback"),
    path("sentiment-analysis", admin_views.sentimentanalysis, name="sentiment_analysis"),
    path("sentiment-analysis-graph", admin_views.sentimentanalysisgraph, name="sentiment_analysis_graph"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
