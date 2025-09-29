import { useState, useEffect, useRef } from "react";
import Webcam from "react-webcam";
import * as mobilenet from "@tensorflow-models/mobilenet";
import * as tf from "@tensorflow/tfjs";
import { razorpayConfig } from "./configs/PaymentConfigs";
import "./App.css";
import api from "./api"; // ✅ Import the pre-configured api helper

function App() {
  const [cart, setCart] = useState([]);
  const [net, setNet] = useState(null);
  const [prediction, setPrediction] = useState("");
  const webcamRef = useRef(null);

  // ✅ State to hold products fetched from the backend
  const [productMap, setProductMap] = useState({});

  // ✅ useEffect to load the AI model and fetch products from the backend
  useEffect(() => {
    const loadData = async () => {
      // 1. Set up TensorFlow backend and load the MobileNet model
      await tf.setBackend("cpu");
      await tf.ready();
      const model = await mobilenet.load();
      setNet(model);

      // 2. Fetch products from your FastAPI backend
      try {
        const response = await api.get("/products");
        const productsFromApi = response.data; // This is an array of products

        // Convert the array into a map for easy lookup, similar to the old productDB
        const newProductMap = {};
        productsFromApi.forEach((p) => {
          // Add aliases for matching, especially for the phone
          if (p.id === "mobile") {
            [
              "mobile",
              "cellphone",
              "cellular phone",
              "cellular telephone",
              "smartphone",
              "telephone",
            ].forEach((alias) => {
              newProductMap[alias] = p;
            });
          } else {
            // Map product name (e.g., "banana") to the product object
            newProductMap[p.name.toLowerCase()] = p;
          }
        });
        setProductMap(newProductMap);
        console.log("Products loaded from backend:", newProductMap);
      } catch (error) {
        console.error("Failed to fetch products:", error);
        alert("Could not connect to the backend. Please ensure it's running.");
      }
    };
    loadData();
  }, []);

  const captureAndDetect = async () => {
    if (
      net &&
      webcamRef.current !== null &&
      webcamRef.current.video.readyState === 4
    ) {
      const img = webcamRef.current.getScreenshot();
      const imageElement = new Image();
      imageElement.src = img;
      imageElement.onload = async () => {
        const results = await net.classify(imageElement);
        if (results.length > 0) {
          const label = results[0].className.toLowerCase();
          setPrediction(label);

          const normalize = (str) => str.replace(/[\s,-]/g, "");
          const normalizedLabel = normalize(label);

          // Find a matching product key in our productMap from the backend
          const matchedKey = Object.keys(productMap).find((key) =>
            normalizedLabel.includes(normalize(key))
          );

          const matchedProduct = matchedKey ? productMap[matchedKey] : null;

          // ✅ Log every detection to the backend
          try {
            await api.post("/detection", {
              raw_label: label,
              matched_product_id: matchedProduct ? matchedProduct.id : null,
              matched_name: matchedProduct ? matchedProduct.name : null,
            });
          } catch (error) {
            console.error("Failed to log detection:", error);
          }

          if (matchedProduct) {
            addToCart(matchedProduct);
          } else {
            alert("Unknown product: " + label);
          }
        }
      };
    }
  };

  const addToCart = (product) => {
    setCart((prev) => {
      const existing = prev.find((p) => p.id === product.id);
      if (existing) {
        return prev.map((p) =>
          p.id === product.id ? { ...p, quantity: p.quantity + 1 } : p
        );
      }
      return [...prev, { ...product, quantity: 1 }];
    });
  };

  // ✅ Renamed handlePayment to handleCheckout for clarity
  const handleCheckout = async () => {
    if (cart.length === 0) {
      alert("Cart is empty!");
      return;
    }

    // 1. Prepare the order payload for the backend API
    const orderPayload = {
      total_amount: total,
      items: cart.map((item) => ({
        product_id: item.id,
        quantity: item.quantity,
        unit_price: item.price,
      })),
    };

    try {
      // 2. Send the cart data to the backend's /checkout endpoint
      const response = await api.post("/checkout", orderPayload);
      console.log("Order created successfully in backend:", response.data);
      const orderIdFromBackend = response.data.id;

      // 3. If the order is created, proceed to Razorpay payment
      const options = {
        key: razorpayConfig.key,
        amount: total * 100, // amount in the smallest currency unit
        currency: razorpayConfig.currency,
        name: razorpayConfig.name,
        description: `Order ID: ${orderIdFromBackend}`, // Use the real order ID
        handler: (res) => {
          console.log("Payment successful", res);
          alert(`Payment successful for Order ID: ${orderIdFromBackend}!`);
          setCart([]); // Clear the cart after successful payment
        },
        prefill: {
          name: "Paranthaman L",
          email: "paranthaman@gmail.com",
          contact: ,
        },
        theme: { color: "#183837" },
      };
      const pay = new window.Razorpay(options);
      pay.open();
    } catch (error) {
      console.error(
        "Checkout failed:",
        error.response ? error.response.data : error.message
      );
      alert(
        `Checkout failed: ${
          error.response?.data?.detail || "Please try again."
        }`
      );
    }
  };

  const total = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);

  return (
    <div className="flex items-center h-screen p-10 w-full gap-10 bg-gray-200">
      {/* Left: AI Camera */}
      <div className="flex w-1/2 bg-white text-black h-11/12 flex-col justify-center items-center rounded-xl shadow-lg">
        <h2 className="text-lg font-bold mb-4">AI Camera Scanner</h2>
        <Webcam
          ref={webcamRef}
          screenshotFormat="image/jpeg"
          className="h-96 w-full rounded-xl"
        />
        <button
          onClick={captureAndDetect}
          className="mt-4 p-2 bg-blue-600 text-white rounded-xl"
        >
          Detect Product
        </button>
        <p className="mt-4">Prediction: {prediction}</p>
      </div>

      {/* Right: Cart */}
      <div className="flex w-1/2 h-11/12 flex-col bg-white text-black p-6 rounded-xl shadow-lg">
        <h2 className="text-xl font-bold mb-4">Cart Details</h2>
        <div className="flex-1 overflow-y-auto text">
          {cart.length === 0 ? (
            <p>No items in cart</p>
          ) : (
            cart.map((item, i) => (
              <div key={i} className="flex justify-between border-b py-2">
                <p>
                  {item.name} (x{item.quantity})
                </p>
                <p>₹{item.price * item.quantity}</p>
              </div>
            ))
          )}
        </div>
        <p className="font-bold mt-4">Total: ₹{total.toFixed(2)}</p>
        <button
          className="p-3 mt-4 bg-green-600 text-white rounded-xl"
          onClick={handleCheckout} // ✅ Use the new handleCheckout function
        >
          Checkout
        </button>
      </div>
    </div>
  );
}

export default App;