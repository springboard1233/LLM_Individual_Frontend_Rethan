import React, { createContext, useContext, useState } from 'react';

interface Transaction {
  transaction_id: string;
  customer_id: string;
  transaction_amount: number;
  channel: string;
  timestamp: string;
  is_fraud: number;
  risk_score: number;
  kyc_verified?: boolean;
  account_age_days?: number;
}

interface DatasetSummary {
  total_transactions: number;
  fraud_count: number;
  fraud_percentage: number;
  avg_fraud_risk_score: number;
  highest_risk_transaction: {
    id: string;
    score: number;
    amount: number;
  };
}

interface DataContextType {
  transactions: Transaction[];
  summary: DatasetSummary | null;
  updateDataset: (transactions: Transaction[], summary: DatasetSummary) => void;
  clearDataset: () => void;
}

const DataContext = createContext<DataContextType | undefined>(undefined);

export const useData = () => {
  const context = useContext(DataContext);
  if (context === undefined) {
    throw new Error('useData must be used within a DataProvider');
  }
  return context;
};

export const DataProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [summary, setSummary] = useState<DatasetSummary | null>(null);

  const updateDataset = (newTransactions: Transaction[], newSummary: DatasetSummary) => {
    setTransactions(newTransactions);
    setSummary(newSummary);
  };

  const clearDataset = () => {
    setTransactions([]);
    setSummary(null);
  };

  return (
    <DataContext.Provider value={{ transactions, summary, updateDataset, clearDataset }}>
      {children}
    </DataContext.Provider>
  );
};