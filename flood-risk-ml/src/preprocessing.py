import logging
from pathlib import Path
from typing import Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif, mutual_info_classif
from sklearn.metrics import classification_report, confusion_matrix
import joblib

from configs.config import DataConfig, ModelConfig
from src.logger import setup_logger


logger = setup_logger(__name__)


class DataPreprocessor:
    def __init__(self, config: DataConfig) -> None:
        self.config = config
        self.scaler: Optional[StandardScaler] = None
        self.feature_selector: Optional[SelectKBest] = None
        self.selected_features: list = []
        
    def load_data(self) -> pd.DataFrame:
        logger.info(f"Loading data from {self.config.raw_data_path}")
        df = pd.read_csv(self.config.raw_data_path)
        logger.info(f"Loaded {len(df)} records with {len(df.columns)} columns")
        return df
    
    def perform_eda(self, df: pd.DataFrame) -> dict:
        logger.info("Performing Exploratory Data Analysis")
        
        eda_report = {
            "shape": df.shape,
            "columns": df.columns.tolist(),
            "dtypes": df.dtypes.to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "target_distribution": df["occured"].value_counts().to_dict(),
            "statistics": df.describe().to_dict(),
            "correlation_with_target": df.corr()["occured"].to_dict(),
        }
        
        logger.info(f"Target distribution: {eda_report['target_distribution']}")
        logger.info(f"Missing values per column: {eda_report['missing_values']}")
        
        self._check_class_imbalance(df)
        
        return eda_report
    
    def _check_class_imbalance(self, df: pd.DataFrame) -> None:
        target_counts = df["occured"].value_counts()
        imbalance_ratio = target_counts.max() / target_counts.min()
        logger.warning(f"Class imbalance ratio: {imbalance_ratio:.2f}")
        
        if imbalance_ratio > 2:
            logger.warning("Significant class imbalance detected. Consider using class weights.")
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Cleaning data")
        
        df_clean = df.copy()
        
        numerical_cols = df_clean.select_dtypes(include=[np.number]).columns
        for col in numerical_cols:
            if df_clean[col].isnull().sum() > 0:
                median_val = df_clean[col].median()
                df_clean[col].fillna(median_val, inplace=True)
                logger.info(f"Filled {col} missing values with median: {median_val}")
        
        df_clean.drop_duplicates(inplace=True)
        logger.info(f"Shape after cleaning: {df_clean.shape}")
        
        return df_clean
    
    def select_features(self, df: pd.DataFrame, k: int = 5) -> list:
        logger.info(f"Performing automatic feature selection (k={k})")
        
        feature_cols = ["Rainfall", "Elevation", "Slope", "distance", "Total Affected", "Total Deaths", "duration"]
        feature_cols = [col for col in feature_cols if col in df.columns]
        
        X = df[feature_cols].values
        y = df["occured"].values
        
        f_scores = f_classif(X, y)[0]
        mi_scores = mutual_info_classif(X, y, random_state=42)
        
        feature_importance = pd.DataFrame({
            "feature": feature_cols,
            "f_score": f_scores,
            "mi_score": mi_scores,
            "combined_score": f_scores / f_scores.max() + mi_scores / mi_scores.max()
        }).sort_values("combined_score", ascending=False)
        
        logger.info(f"Feature importance ranking:\n{feature_importance.to_string()}")
        
        self.selected_features = feature_importance.head(k)["feature"].tolist()
        logger.info(f"Selected features: {self.selected_features}")
        
        return self.selected_features
    
    def prepare_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, StandardScaler]:
        logger.info("Preparing data for training")
        
        if not self.selected_features:
            self.select_features(df)
        
        X = df[self.selected_features].values
        y = df["occured"].values
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=self.config.test_size,
            random_state=self.config.random_state,
            stratify=y
        )
        
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        logger.info(f"Training set size: {len(X_train)}, Test set size: {len(X_test)}")
        
        self._save_preprocessor()
        
        return X_train_scaled, X_test_scaled, y_train, y_test
    
    def _save_preprocessor(self) -> None:
        self.config.processed_data_path.mkdir(parents=True, exist_ok=True)
        
        joblib.dump(self.scaler, self.config.processed_data_path / "scaler.pkl")
        joblib.dump(self.selected_features, self.config.processed_data_path / "selected_features.pkl")
        logger.info("Preprocessor saved successfully")
    
    def get_feature_names(self) -> list:
        return self.selected_features if self.selected_features else []
