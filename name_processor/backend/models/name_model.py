from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime

@dataclass
class NameProcessingRequest:
    """Модель запроса на обработку имени"""
    name: str
    language: str = 'ru'
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

@dataclass
class NameProcessingResult:
    """Модель результата обработки имени"""
    status: str
    original_name: str
    processed_name: str
    gender: str
    confidence: float
    corrections: List[str]
    language: str
    processing_time_ms: float
    error: Optional[str] = None
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def to_dict(self) -> dict:
        """Преобразование в словарь для JSON сериализации"""
        return {
            'status': self.status,
            'original_name': self.original_name,
            'processed_name': self.processed_name,
            'gender': self.gender,
            'confidence': self.confidence,
            'corrections': self.corrections,
            'language': self.language,
            'processing_time_ms': self.processing_time_ms,
            'error': self.error,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

@dataclass
class BatchProcessingRequest:
    """Модель запроса на пакетную обработку имен"""
    names: List[str]
    language: str = 'ru'
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

@dataclass
class ProcessingStatistics:
    """Модель статистики обработки"""
    total_processed: int
    successful_processing: int
    failed_processing: int
    average_processing_time_ms: float
    cache_hit_rate: float
    ollama_health: bool
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def to_dict(self) -> dict:
        """Преобразование в словарь для JSON сериализации"""
        return {
            'total_processed': self.total_processed,
            'successful_processing': self.successful_processing,
            'failed_processing': self.failed_processing,
            'average_processing_time_ms': self.average_processing_time_ms,
            'cache_hit_rate': self.cache_hit_rate,
            'ollama_health': self.ollama_health,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }
