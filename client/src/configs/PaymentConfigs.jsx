const razorpayConfig = {
    key: import.meta.env.VITE_RAZORPAY_KEY,
    key_secret: import.meta.env.VITE_RAZORPAY_SECRET_KEY,
    currency: "INR",
    name: 'FastBillingX',
}
export { razorpayConfig }