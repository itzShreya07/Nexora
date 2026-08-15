import {
  BrowserRouter,
  Routes,
  Route,
} from "react-router-dom";

import Layout from "../components/Layout";
import Dashboard from "../pages/Dashboard";
import Transactions from "../pages/Transactions";
import TransactionDetails from "../pages/TransactionDetails";

import Cases from "../pages/Cases";
import CaseDetails from "../pages/CaseDetails";

import Alerts from "../pages/Alerts";
import AlertDetails from "../pages/AlertDetails";

import Analytics from "../pages/Analytics";
import Notifications from "../pages/Notifications";

import Reports from "../pages/Reports";
import FraudNetwork from "../pages/FraudNetwork";

export default function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route
            path="/"
            element={<Dashboard />}
          />

          <Route
            path="/dashboard"
            element={<Dashboard />}
          />

          <Route
            path="/transactions"
            element={<Transactions />}
          />

          <Route
            path="/transactions/:id"
            element={<TransactionDetails />}
          />

          <Route
            path="/cases"
            element={<Cases />}
          />

          <Route
            path="/cases/:id"
            element={<CaseDetails />}
          />

          <Route
            path="/alerts"
            element={<Alerts />}
          />

          <Route
            path="/alerts/:id"
            element={<AlertDetails />}
          />

          <Route
            path="/analytics"
            element={<Analytics />}
          />

          <Route
            path="/fraud-network"
            element={<FraudNetwork />}
          />

          <Route
            path="/notifications"
            element={<Notifications />}
          />
          <Route
            path="/reports"
            element={<Reports />}
          />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}