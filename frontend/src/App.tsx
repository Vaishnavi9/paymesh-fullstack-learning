import "./App.css";
import { useState } from "react";
import { MerchantList } from "./features/merchants/components/MerchantList";
import type { MerchantStatus } from "./features/merchants/types";

function App() {
  const [selectedStatus, setSelectedStatus] =
    useState<MerchantStatus>("PAUSED");
  return (
    <div>
      <MerchantList status={selectedStatus} />
      <button type="button" onClick={() => setSelectedStatus("ACTIVE")}>
        Show active merchants
      </button>
      <button type="button" onClick={() => setSelectedStatus("PAUSED")}>
        Show paused merchants
      </button>
    </div>
  );
}

export default App;
