import { useState } from "react";
import {
  Alert,
  Button,
  MenuItem,
  Paper,
  Stack,
  TextField,
  Typography,
} from "@mui/material";

type PaymentFormValues = {
  merchantId: string;
  merchantReference: string;
  currencyCode: "EUR" | "USD";
  // Inputs hold text, including an empty value. Convert to a number for the API later.
  amountMinor: string;
};

const initialForm: PaymentFormValues = {
  merchantId: "",
  merchantReference: "",
  currencyCode: "EUR",
  amountMinor: "",
};

// Checks UUID format only. The backend must also check whether the merchant exists.
const uuidPattern =
  "[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}";

export default function PaymentFormPractice() {
  const [form, setForm] = useState<PaymentFormValues>(initialForm);
  const [hasCheckedForm, setHasCheckedForm] = useState(false);

  return (
    <Paper
      variant="outlined"
      sx={{ maxWidth: 560, mx: "auto", my: 4, p: { xs: 2, sm: 3 } }}
    >
      <Stack
        component="form"
        spacing={2}
        aria-labelledby="payment-form-title"
        onSubmit={(event) => {
          // Native browser validation runs before this handler. No API call yet.
          event.preventDefault();
          setHasCheckedForm(true);
        }}
      >
        <Typography id="payment-form-title" component="h1" variant="h5">
          Create a payment
        </Typography>

        <TextField
          id="merchantId"
          name="merchantId"
          label="Merchant ID"
          type="text"
          value={form.merchantId}
          onChange={(event) => {
            const value = event.target.value;
            setHasCheckedForm(false);
            setForm((current) => ({ ...current, merchantId: value }));
          }}
          required
          fullWidth
          helperText="Enter the UUID of an existing merchant."
          slotProps={{
            htmlInput: {
              pattern: uuidPattern,
              maxLength: 36,
              title: "Use a UUID in the form xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx.",
            },
          }}
        />

        <TextField
          id="merchantReference"
          name="merchantReference"
          label="Merchant reference"
          type="text"
          value={form.merchantReference}
          onChange={(event) => {
            const value = event.target.value;
            setHasCheckedForm(false);
            setForm((current) => ({ ...current, merchantReference: value }));
          }}
          required
          fullWidth
          helperText="Your order reference: 1–80 characters, not just spaces."
          slotProps={{
            htmlInput: {
              maxLength: 80,
              pattern: ".*\\S.*",
              title: "Enter a reference containing at least one non-space character.",
            },
          }}
        />

        <TextField
          select
          id="currencyCode"
          name="currencyCode"
          label="Currency"
          value={form.currencyCode}
          onChange={(event) => {
            const value = event.target.value;
            // Narrow the string to one of the currency values allowed by our form type.
            if (value !== "EUR" && value !== "USD") return;
            setHasCheckedForm(false);
            setForm((current) => ({ ...current, currencyCode: value }));
          }}
          required
          fullWidth
        >
          <MenuItem value="EUR">EUR — Euro</MenuItem>
          <MenuItem value="USD">USD — US dollar</MenuItem>
        </TextField>

        <TextField
          id="amountMinor"
          name="amountMinor"
          label="Amount in minor units"
          type="number"
          value={form.amountMinor}
          onChange={(event) => {
            const value = event.target.value;
            setHasCheckedForm(false);
            setForm((current) => ({ ...current, amountMinor: value }));
          }}
          required
          fullWidth
          helperText={`Positive whole numbers only. 150 = ${form.currencyCode === "EUR" ? "€1.50" : "$1.50"}.`}
          slotProps={{
            htmlInput: {
              min: 1,
              step: 1,
              // Keep amounts within JavaScript's exact integer range.
              max: Number.MAX_SAFE_INTEGER,
            },
          }}
        />

        {hasCheckedForm && (
          <Alert severity="success" role="status">
            Form checks passed. No payment has been created.
          </Alert>
        )}

        <Stack direction={{ xs: "column", sm: "row" }} spacing={1}>
          <Button type="submit" variant="contained">
            Check inputs
          </Button>
          <Button
            type="button"
            variant="outlined"
            onClick={() => {
              setForm({ ...initialForm });
              setHasCheckedForm(false);
            }}
          >
            Clear form
          </Button>
        </Stack>
      </Stack>
    </Paper>
  );
}
