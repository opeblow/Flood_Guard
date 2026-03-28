import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from torch import Tensor
import numpy as np
from typing import Tuple, Optional
from pathlib import Path
import joblib

from src.model import FloodRiskClassifier, FocalLoss
from src.logger import setup_logger


logger = setup_logger(__name__)


class ModelTrainer:
    def __init__(
        self,
        input_size: int,
        hidden_sizes: list = None,
        output_size: int = 1,
        dropout: float = 0.3,
        learning_rate: float = 0.001,
        class_weights: Optional[np.ndarray] = None
    ) -> None:
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
        
        self.model = FloodRiskClassifier(
            input_size=input_size,
            hidden_sizes=hidden_sizes,
            output_size=output_size,
            dropout=dropout
        ).to(self.device)
        
        self.criterion = FocalLoss(alpha=1.0, gamma=2.0)
        self.optimizer = torch.optim.Adam(self.model.parameters(), lr=learning_rate)
        self.scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer, mode='min', factor=0.5, patience=5, verbose=True
        )
        
        self.class_weights = class_weights
        self.best_loss: Optional[float] = None
        self.patience_counter: int = 0
        
    def create_dataloaders(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_test: np.ndarray,
        y_test: np.ndarray,
        batch_size: int = 32
    ) -> Tuple[DataLoader, DataLoader]:
        train_dataset = TensorDataset(
            torch.FloatTensor(X_train),
            torch.FloatTensor(y_train).unsqueeze(1)
        )
        test_dataset = TensorDataset(
            torch.FloatTensor(X_test),
            torch.FloatTensor(y_test).unsqueeze(1)
        )
        
        train_loader = DataLoader(
            train_dataset,
            batch_size=batch_size,
            shuffle=True,
            num_workers=0
        )
        test_loader = DataLoader(
            test_dataset,
            batch_size=batch_size,
            shuffle=False,
            num_workers=0
        )
        
        return train_loader, test_loader
    
    def train_epoch(self, train_loader: DataLoader) -> float:
        self.model.train()
        total_loss = 0.0
        num_batches = 0
        
        for X_batch, y_batch in train_loader:
            X_batch = X_batch.to(self.device)
            y_batch = y_batch.to(self.device)
            
            self.optimizer.zero_grad()
            outputs = self.model(X_batch)
            loss = self.criterion(outputs, y_batch)
            loss.backward()
            
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            
            self.optimizer.step()
            
            total_loss += loss.item()
            num_batches += 1
        
        return total_loss / num_batches
    
    def evaluate(self, test_loader: DataLoader) -> Tuple[float, dict]:
        self.model.eval()
        total_loss = 0.0
        all_preds = []
        all_targets = []
        
        with torch.no_grad():
            for X_batch, y_batch in test_loader:
                X_batch = X_batch.to(self.device)
                y_batch = y_batch.to(self.device)
                
                outputs = self.model(X_batch)
                loss = self.criterion(outputs, y_batch)
                
                total_loss += loss.item()
                
                preds = (outputs > 0.5).float()
                all_preds.extend(preds.cpu().numpy().flatten())
                all_targets.extend(y_batch.cpu().numpy().flatten())
        
        avg_loss = total_loss / len(test_loader)
        
        metrics = self._calculate_metrics(np.array(all_preds), np.array(all_targets))
        
        return avg_loss, metrics
    
    def _calculate_metrics(self, y_pred: np.ndarray, y_true: np.ndarray) -> dict:
        tp = np.sum((y_pred == 1) & (y_true == 1))
        tn = np.sum((y_pred == 0) & (y_true == 0))
        fp = np.sum((y_pred == 1) & (y_true == 0))
        fn = np.sum((y_pred == 0) & (y_true == 1))
        
        accuracy = (tp + tn) / (tp + tn + fp + fn)
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "confusion_matrix": {"tp": int(tp), "tn": int(tn), "fp": int(fp), "fn": int(fn)}
        }
    
    def train(
        self,
        train_loader: DataLoader,
        test_loader: DataLoader,
        epochs: int = 100,
        patience: int = 10,
        min_delta: float = 0.001
    ) -> dict:
        logger.info(f"Starting training for {epochs} epochs")
        
        training_history = {
            "train_loss": [],
            "test_loss": [],
            "test_accuracy": [],
            "test_f1": []
        }
        
        for epoch in range(epochs):
            train_loss = self.train_epoch(train_loader)
            test_loss, metrics = self.evaluate(test_loader)
            
            training_history["train_loss"].append(train_loss)
            training_history["test_loss"].append(test_loss)
            training_history["test_accuracy"].append(metrics["accuracy"])
            training_history["test_f1"].append(metrics["f1_score"])
            
            self.scheduler.step(test_loss)
            
            logger.info(
                f"Epoch {epoch+1}/{epochs} | "
                f"Train Loss: {train_loss:.4f} | "
                f"Test Loss: {test_loss:.4f} | "
                f"Accuracy: {metrics['accuracy']:.4f} | "
                f"F1: {metrics['f1_score']:.4f}"
            )
            
            if self.best_loss is None or test_loss < self.best_loss - min_delta:
                self.best_loss = test_loss
                self.patience_counter = 0
                self.save_model("models/best_model.pt")
                logger.info(f"New best model saved with loss: {test_loss:.4f}")
            else:
                self.patience_counter += 1
                
            if self.patience_counter >= patience:
                logger.info(f"Early stopping triggered after {epoch+1} epochs")
                break
        
        return training_history
    
    def save_model(self, path: str) -> None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        torch.save({
            "model_state_dict": self.model.state_dict(),
            "model_config": {
                "input_size": self.model.input_size,
                "output_size": self.model.output_size,
            }
        }, path)
        logger.info(f"Model saved to {path}")
    
    def load_model(self, path: str) -> None:
        checkpoint = torch.load(path, map_location=self.device)
        self.model.load_state_dict(checkpoint["model_state_dict"])
        logger.info(f"Model loaded from {path}")
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        self.model.eval()
        with torch.no_grad():
            X_tensor = torch.FloatTensor(X).to(self.device)
            outputs = self.model(X_tensor)
            predictions = (outputs > 0.5).cpu().numpy().flatten()
        return predictions
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        self.model.eval()
        with torch.no_grad():
            X_tensor = torch.FloatTensor(X).to(self.device)
            outputs = self.model(X_tensor)
        return outputs.cpu().numpy().flatten()
