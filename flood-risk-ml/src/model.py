from typing import Optional
import torch
import torch.nn as nn
from torch import Tensor


class FloodRiskClassifier(nn.Module):
    def __init__(
        self,
        input_size: int,
        hidden_sizes: list = None,
        output_size: int = 1,
        dropout: float = 0.3
    ) -> None:
        super().__init__()
        
        if hidden_sizes is None:
            hidden_sizes = [64, 32, 16]
            
        self.input_size = input_size
        self.output_size = output_size
        
        layers = []
        prev_size = input_size
        
        for i, hidden_size in enumerate(hidden_sizes):
            layers.append(nn.Linear(prev_size, hidden_size))
            layers.append(nn.BatchNorm1d(hidden_size))
            layers.append(nn.ReLU())
            layers.append(nn.Dropout(dropout))
            prev_size = hidden_size
        
        self.feature_extractor = nn.Sequential(*layers)
        
        self.classifier = nn.Sequential(
            nn.Linear(prev_size, output_size),
            nn.Sigmoid()
        )
        
        self._initialize_weights()
    
    def _initialize_weights(self) -> None:
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.kaiming_normal_(module.weight, mode='fan_in', nonlinearity='relu')
                if module.bias is not None:
                    nn.init.constant_(module.bias, 0)
            elif isinstance(module, nn.BatchNorm1d):
                nn.init.constant_(module.weight, 1)
                nn.init.constant_(module.bias, 0)
    
    def forward(self, x: Tensor) -> Tensor:
        features = self.feature_extractor(x)
        output = self.classifier(features)
        return output
    
    def get_feature_embeddings(self, x: Tensor) -> Tensor:
        return self.feature_extractor(x)


class FocalLoss(nn.Module):
    def __init__(self, alpha: float = 1.0, gamma: float = 2.0) -> None:
        super().__init__()
        self.alpha = alpha
        self.gamma = gamma
    
    def forward(self, inputs: Tensor, targets: Tensor) -> Tensor:
        bce_loss = nn.functional.binary_cross_entropy(inputs, targets, reduction='none')
        pt = torch.exp(-bce_loss)
        focal_loss = self.alpha * (1 - pt) ** self.gamma * bce_loss
        return focal_loss.mean()
