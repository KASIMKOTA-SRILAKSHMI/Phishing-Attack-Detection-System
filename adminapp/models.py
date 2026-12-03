from djongo import models  # ✅ Use Djongo models


class BaseModelWithAutoIncrement(models.Model):
    S_NO = models.AutoField(primary_key=True)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.S_NO:
            last_model = self.__class__.objects.all().order_by('-S_NO').first()
            self.S_NO = (last_model.S_NO + 1) if last_model and last_model.S_NO else 1
        super().save(*args, **kwargs)


from bson import ObjectId

from django.db import models
from bson import ObjectId

from djongo import models



class UploadDatasetModel(models.Model):
    dataset = models.FileField(upload_to="dataset/")
    file_size = models.PositiveIntegerField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.dataset)

    class Meta:
        db_table = "upload_dataset"





class RandomForestModel(BaseModelWithAutoIncrement):
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    F1_Score = models.FloatField()
    Recall = models.FloatField()
    Name = models.CharField(max_length=100)

    class Meta:
        db_table = 'Random_Forest'


class ANNModel(BaseModelWithAutoIncrement):
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    F1_Score = models.FloatField()
    Recall = models.FloatField()
    Name = models.CharField(max_length=100)

    class Meta:
        db_table = 'ANN'


class LightgbmModel(BaseModelWithAutoIncrement):
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    F1_Score = models.FloatField()
    Recall = models.FloatField()
    Name = models.CharField(max_length=100)

    class Meta:
        db_table = 'Lightgbm'


class DecisionTreeModel(BaseModelWithAutoIncrement):
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    F1_Score = models.FloatField()
    Recall = models.FloatField()
    Name = models.CharField(max_length=100)

    class Meta:
        db_table = 'Decision_Tree'


class LogisticRegressionModel(BaseModelWithAutoIncrement):
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    F1_Score = models.FloatField()
    Recall = models.FloatField()
    Name = models.CharField(max_length=100)

    class Meta:
        db_table = 'Logistic_Regression'


class AdaBoostModel(BaseModelWithAutoIncrement):
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    F1_Score = models.FloatField()
    Recall = models.FloatField()
    Name = models.CharField(max_length=100)

    class Meta:
        db_table = 'AdaBoost'


class XGBoostModel(BaseModelWithAutoIncrement):
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    F1_Score = models.FloatField()
    Recall = models.FloatField()
    Name = models.CharField(max_length=100)

    class Meta:
        db_table = 'XGBoost'


class ComparisonGraphModel(models.Model):
    S_No = models.AutoField(primary_key=True)
    Cnn = models.CharField(max_length=10, null=True)
    MobileNet = models.CharField(max_length=10, null=True)
    Densenet = models.CharField(max_length=10, null=True)

    class Meta:
        db_table = "Comparisongraph"
