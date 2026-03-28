#!/usr/bin/env python3
"""
Main training script for Flood Risk Prediction Model
Trains a PyTorch neural network on flood dataset
"""

import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))

from configs.config import DataConfig, ModelConfig, TrainingConfig
from src.preprocessing import DataPreprocessor
from src.training import ModelTrainer
from src.logger import setup_logger


logger = setup_logger(__name__)


def plot_eda(df: pd.DataFrame, output_dir: Path) -> None:
    logger.info("Generating EDA visualizations")
    
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    df["occured"].value_counts().plot(kind='bar', ax=axes[0, 0], color=['steelblue', 'coral'])
    axes[0, 0].set_title('Target Distribution (Flood Occurrence)')
    axes[0, 0].set_xlabel('Occurrence')
    axes[0, 0].set_ylabel('Count')
    
    df["Rainfall"].hist(bins=50, ax=axes[0, 1], color='steelblue', edgecolor='black')
    axes[0, 1].set_title('Rainfall Distribution')
    axes[0, 1].set_xlabel('Rainfall')
    
    df["Elevation"].hist(bins=50, ax=axes[0, 2], color='forestgreen', edgecolor='black')
    axes[0, 2].set_title('Elevation Distribution')
    axes[0, 2].set_xlabel('Elevation')
    
    df.boxplot(column='Rainfall', by='occured', ax=axes[1, 0])
    axes[1, 0].set_title('Rainfall by Flood Occurrence')
    axes[1, 0].set_xlabel('Occurrence')
    axes[1, 0].set_ylabel('Rainfall')
    
    correlation_cols = ['Rainfall', 'Elevation', 'Slope', 'distance', 'occured']
    corr_matrix = df[correlation_cols].corr()
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, ax=axes[1, 1])
    axes[1, 1].set_title('Feature Correlation Matrix')
    
    df.plot(kind='scatter', x='Longitude', y='Latitude', c='occured', 
            cmap='coolwarm', alpha=0.5, ax=axes[1, 2])
    axes[1, 2].set_title('Geographic Distribution of Floods')
    
    plt.tight_layout()
    plt.savefig(output_dir / 'eda_visualizations.png', dpi=150)
    plt.close()
    logger.info(f"EDA visualizations saved to {output_dir / 'eda_visualizations.png'}")


def plot_training_history(history: dict, output_dir: Path) -> None:
    logger.info("Generating training history plots")
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    axes[0].plot(history['train_loss'], label='Train Loss', color='blue')
    axes[0].plot(history['test_loss'], label='Test Loss', color='red')
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Loss')
    axes[0].set_title('Training and Test Loss')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    axes[1].plot(history['test_accuracy'], label='Accuracy', color='green')
    axes[1].plot(history['test_f1'], label='F1 Score', color='orange')
    axes[1].set_xlabel('Epoch')
    axes[1].set_ylabel('Score')
    axes[1].set_title('Test Accuracy and F1 Score')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / 'training_history.png', dpi=150)
    plt.close()
    logger.info(f"Training history saved to {output_dir / 'training_history.png'}")


def main() -> None:
    logger.info("=" * 60)
    logger.info("FLOOD RISK PREDICTION MODEL TRAINING")
    logger.info("=" * 60)
    
    data_config = DataConfig()
    model_config = ModelConfig()
    training_config = TrainingConfig()
    
    preprocessor = DataPreprocessor(data_config)
    
    df = preprocessor.load_data()
    eda_report = preprocessor.perform_eda(df)
    
    output_dir = Path("logs/eda")
    output_dir.mkdir(parents=True, exist_ok=True)
    plot_eda(df, output_dir)
    
    df_clean = preprocessor.clean_data(df)
    
    selected_features = preprocessor.select_features(df_clean, k=5)
    logger.info(f"Automatically selected features: {selected_features}")
    
    X_train, X_test, y_train, y_test = preprocessor.prepare_data(df_clean)
    
    y_array = np.concatenate([y_train, y_test])
    class_counts = np.bincount(y_array.astype(int))
    class_weights = 1.0 / class_counts
    class_weights = class_weights / class_weights.sum() * 2
    logger.info(f"Computed class weights: {class_weights}")
    
    trainer = ModelTrainer(
        input_size=model_config.input_size,
        hidden_sizes=model_config.hidden_sizes,
        output_size=model_config.output_size,
        dropout=model_config.dropout,
        learning_rate=training_config.learning_rate,
        class_weights=class_weights
    )
    
    train_loader, test_loader = trainer.create_dataloaders(
        X_train, y_train, X_test, y_test,
        batch_size=training_config.batch_size
    )
    
    history = trainer.train(
        train_loader=train_loader,
        test_loader=test_loader,
        epochs=training_config.epochs,
        patience=training_config.patience,
        min_delta=training_config.min_delta
    )
    
    trainer.load_model("models/best_model.pt")
    _, final_metrics = trainer.evaluate(test_loader)
    
    logger.info("=" * 60)
    logger.info("FINAL MODEL EVALUATION")
    logger.info("=" * 60)
    logger.info(f"Accuracy:  {final_metrics['accuracy']:.4f}")
    logger.info(f"Precision: {final_metrics['precision']:.4f}")
    logger.info(f"Recall:    {final_metrics['recall']:.4f}")
    logger.info(f"F1 Score:  {final_metrics['f1_score']:.4f}")
    logger.info(f"Confusion Matrix: {final_metrics['confusion_matrix']}")
    
    plot_training_history(history, output_dir)
    
    results_df = pd.DataFrame([final_metrics])
    results_df.to_csv("logs/final_metrics.csv", index=False)
    logger.info("Training complete! Final metrics saved to logs/final_metrics.csv")


if __name__ == "__main__":
    main()
