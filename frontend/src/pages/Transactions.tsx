import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import Layout from "../components/Layout";

import { getTransactions } from "../api/transactionApi";

import type { Transaction } from "../types/transaction";

export default function Transactions() {
  const [transactions, setTransactions] =
    useState<Transaction[]>([]);

  const [loading, setLoading] =
    useState(true);

  const navigate = useNavigate();

  useEffect(() => {
    async function fetchTransactions() {
      try {
        const data =
          await getTransactions();

        setTransactions(data);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    fetchTransactions();
  }, []);

  return (
    <Layout>
      <div
        style={{
          padding: "40px",
        }}
      >
        <h1
          style={{
            color: "#111827",
            fontSize: "36px",
            fontWeight: "700",
            marginBottom: "8px",
          }}
        >
          Transactions
        </h1>

        <p
          style={{
            color: "#6B7280",
            marginBottom: "30px",
          }}
        >
          Monitor and investigate transaction activity.
        </p>

        {loading ? (
          <h3>Loading...</h3>
        ) : (
          <div
            style={{
              background: "#FFFFFF",
              borderRadius: "16px",
              overflow: "hidden",
              boxShadow:
                "0px 4px 12px rgba(0,0,0,0.08)",
            }}
          >
            <table
              style={{
                width: "100%",
                borderCollapse: "collapse",
              }}
            >
              <thead>
                <tr
                  style={{
                    background: "#F9FAFB",
                  }}
                >
                  <th style={thStyle}>
                    Transaction ID
                  </th>

                  <th style={thStyle}>
                    Customer
                  </th>

                  <th style={thStyle}>
                    Account
                  </th>

                  <th style={thStyle}>
                    Amount
                  </th>

                  <th style={thStyle}>
                    Type
                  </th>

                  <th style={thStyle}>
                    Status
                  </th>
                </tr>
              </thead>

              <tbody>
                {transactions.map(
                  (transaction) => (
                    <tr
                      key={
                        transaction.transaction_id
                      }
                      onClick={() =>
                        navigate(
                          `/transactions/${transaction.transaction_id}`
                        )
                      }
                      style={{
                        cursor: "pointer",
                      }}
                    >
                      <td style={tdStyle}>
                        {
                          transaction.transaction_id
                        }
                      </td>

                      <td style={tdStyle}>
                        {
                          transaction.customer_id
                        }
                      </td>

                      <td style={tdStyle}>
                        {
                          transaction.account_id
                        }
                      </td>

                      <td style={tdStyle}>
                        ₹
                        {transaction.amount.toLocaleString()}
                      </td>

                      <td style={tdStyle}>
                        {
                          transaction.transaction_type
                        }
                      </td>

                      <td style={tdStyle}>
                        {
                          transaction.status
                        }
                      </td>
                    </tr>
                  )
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </Layout>
  );
}

const thStyle = {
  padding: "16px",
  textAlign: "left" as const,
  borderBottom: "1px solid #E5E7EB",
};

const tdStyle = {
  padding: "16px",
  borderBottom: "1px solid #F3F4F6",
};