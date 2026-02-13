from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Input
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping
import numpy as np

class LSTMWrapper(BaseEstimator, RegressorMixin):
    def __init__(self, units=50, dropout=0.2, epochs=50, batch_size=32, learning_rate=0.001):
        self.units = units
        self.dropout = dropout
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.model = None
        self.y_scaler = MinMaxScaler() 
        
    def fit(self, X, y):
    
        y = np.array(y).reshape(-1, 1)
        self.y_scaler.fit(y)
        y_scaled = self.y_scaler.transform(y)
        
        #Reshape X to 3D [samples, time_steps, features]
        X_array = np.array(X)
        X_reshaped = X_array.reshape((X_array.shape[0], 1, X_array.shape[1]))
        
        # Model construction
        self.model = Sequential([
            Input(shape=(1, X_array.shape[1])),
            LSTM(self.units, return_sequences=False),
            Dropout(self.dropout),
            Dense(1) 
        ])
        
        optimizer = Adam(learning_rate=self.learning_rate)
        self.model.compile(optimizer=optimizer, loss='mse')
        
        # 4. Training model
        early_stop = EarlyStopping(monitor='loss', patience=5, restore_best_weights=True)
        self.model.fit(
            X_reshaped, y_scaled,
            epochs=self.epochs,
            batch_size=self.batch_size,
            verbose=0,
            callbacks=[early_stop]
        )
        return self

    def predict(self, X):
        X_array = np.array(X)
        X_reshaped = X_array.reshape((X_array.shape[0], 1, X_array.shape[1]))
        
        # Prediction (in scale  0-1)
        pred_scaled = self.model.predict(X_reshaped, verbose=0)
        
        # Reversing scaling (return to MW)
        pred_mw = self.y_scaler.inverse_transform(pred_scaled)
        
        return pred_mw.flatten()