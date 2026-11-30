// JavaScript and TypeScript practice for our React merchant screen.
// You write the solutions. We add one exercise at a time.
// This file runs separately from the React application.
// Run from the frontend project folder: node practice/js-ts-practice.ts
// Node executes supported TypeScript syntax without checking types.
// We will practise type checking separately when we introduce annotations.
//
// Route through the concepts, using one small example throughout:
// arrays and objects -> callbacks -> map/filter/find -> sorting/grouping
// -> copying and mutation -> null handling -> types and narrowing
// -> dates -> promises/async/await -> errors -> focused tests.
// After each exercise, find the same mechanism in the React feature.
//
// Exercise 1: Create and inspect an array.
// Requirement: store three merchant names in their supplied order.
// Input: "North Fitness", "South Fitness", "Atlas Gym".
// Create a variable named merchantNames containing those three strings.
// Print the number of elements using console.log and the array's length.
// Expected console output: 3.
// Write your solution below, then predict the output before running.

const merchantNames = ["North Fitness", "South Fitness", "Atlas Gym"];

// cannot reassign const
const names = ["North Fitness"];
names.push("South Fitness");

let count = 0;
count = count + 1;

const merchantName: string | undefined = merchantNames[3];

// if (merchantName != undefined) {
//   console.log(merchantName.toUpperCase());
// } else console.log("No merchant found");

const uppercaseNames = merchantNames.map((merchant) => merchant.toUpperCase());

// console.log(uppercaseNames);

// normalise searchTerm outside the mapping and filtering
// const searchTerm = "Fitness";
// const normalizedSearch = searchTerm.trim().toLocaleLowerCase();

// const fitnessNames = merchantNames.filter((merchantName) => {
//   return merchantName.toLocaleLowerCase().includes(normalizedSearch);
// });

// // console.log(fitnessNames);

// const firstFitnessName = merchantNames.find((merchantName) =>
//   merchantName.toLocaleLowerCase().includes(normalizedSearch),
// );

// if (firstFitnessName) console.log(firstFitnessName.toUpperCase());
// else console.log("No merchant found");

// function processPayment() {
//   console.log("Payment started");
//   console.log("Payment finished");
// }

// setTimeout(processPayment, 0);
// console.log("Request received");

async function getPayment() {
  const response = await fetch(
    "http://127.0.0.1:18080/api/v1/payments?status=CREATED",
  );
  if (!response.ok) {
    throw new Error("Payment request failed");
  }
  return await response.json();
}

let isLoading = true;

try {
  const payments = await getPayment();
  const payment = payments[0];

  if (payment !== undefined) {
    // console.log(payment.merchantReference);
  } else {
    // console.log("No payments found");
  }
} catch {
  // console.error("Could not load payment status");
} finally {
  isLoading = false;
  // console.log("Payment status check finished");
}

// console.log(isLoading);

export {};

const payments = [
  { merchantReference: "P43", amountMinor: 700, status: "CREATED" },
  { merchantReference: "P44", amountMinor: 500, status: "CAPTURED" },
];

const paymentReferences = payments.map((payment) => payment.merchantReference);
const paymentReferencesWithAmountMinorAtleast500 = payments
  .filter(
    (payment) => payment.amountMinor >= 500 && payment.status === "CREATED",
  )
  .map((payment) => payment.merchantReference);

// console.log(paymentReferencesWithAmountMinorAtleast500);

const hasCapturedPayment: boolean = payments.some(
  (payment) => payment.status === "CAPTURED",
);

// console.log(hasCapturedPayment);

const canSubmit: boolean = payments.length > 0;

const allAmountsPositive =
  canSubmit && payments.every((payment) => payment.amountMinor > 0);

console.log(allAmountsPositive);

type Currency = "EUR" | "USD";
type PaymentStatus = "pending" | "success" | "failed";

type Payment = {
  readonly id: string;
  readonly status: PaymentStatus;
};

const currency: Currency = "EUR";
const other: Currency = "GBP";

const paymentsNew: Payment[] = [
  { id: "pay_101", status: "success" },
  { id: "pay_102", status: "failed" },
  { id: "pay_103", status: "pending" },
];

function getFailedPayments(payments: readonly Payment[]): Payment[] {
  return payments.filter((payment) => payment.status === "failed");
}

const failedPayments = getFailedPayments(paymentsNew);
console.log(failedPayments);
