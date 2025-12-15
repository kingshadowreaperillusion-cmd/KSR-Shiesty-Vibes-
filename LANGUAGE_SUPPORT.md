# KSR Shiesty Vibes IDE - Language Support

## 🎯 Supported Languages (17 Total)

### ✅ Fully Supported (Pre-Installed)

| Language | Extension | Execution | Status |
|----------|-----------|-----------|--------|
| **JavaScript** | `.js` | Node.js | ✅ Ready |
| **TypeScript** | `.ts` | ts-node | ✅ Ready |
| **Python** | `.py` | Python 3 | ✅ Ready |
| **HTML/CSS/JS** | `.html` | Browser Preview | ✅ Ready |
| **Java** | `.java` | javac + java | ✅ Ready |
| **C** | `.c` | GCC | ✅ Ready |
| **C++** | `.cpp` | G++ | ✅ Ready |
| **Go** | `.go` | Go Runtime | ✅ Ready |
| **Rust** | `.rs` | rustc | ✅ Ready |
| **Bash/Shell** | `.sh` | bash | ✅ Ready |

### 📦 Optional (Install to Use)

| Language | Extension | Install Command | Use Case |
|----------|-----------|-----------------|----------|
| **Ruby** | `.rb` | `apt-get install ruby` | Web (Rails) |
| **PHP** | `.php` | `apt-get install php` | Web Servers |
| **R** | `.r` | `apt-get install r-base` | Data Science/AI |
| **SQL/PostgreSQL** | `.sql` | `apt-get install postgresql-client` | Databases |
| **Kotlin** | `.kt` | [kotlinlang.org](https://kotlinlang.org) | Android Dev |
| **Swift** | `.swift` | [swift.org](https://swift.org/download) | iOS Dev |

---

## 💻 Language Categories

### Web Development
- **JavaScript** - Frontend/Backend (Node.js)
- **TypeScript** - Type-safe JavaScript
- **HTML/CSS/JS** - Full web pages with live preview
- **PHP** - Server-side scripting
- **Ruby** - Ruby on Rails applications

### AI & Data Science
- **Python** - #1 for AI/ML (TensorFlow, PyTorch, scikit-learn)
- **R** - Statistical computing and data analysis
- **SQL/PostgreSQL** - Database queries and analytics

### Systems Programming
- **C** - Low-level systems, embedded
- **C++** - Performance-critical applications
- **Rust** - Memory-safe systems programming
- **Go** - Concurrent systems, microservices

### Enterprise & Mobile
- **Java** - Enterprise applications, Android
- **Kotlin** - Modern Android development
- **Swift** - iOS/macOS applications

### Scripting & Automation
- **Bash/Shell** - System administration, DevOps
- **Python** - General-purpose scripting

---

## 🚀 Quick Examples

### TypeScript (AI/ML Apps)
```typescript
// Type-safe AI model interface
interface MLModel {
  predict(input: number[]): number[];
  train(data: TrainingData): void;
}

class NeuralNetwork implements MLModel {
  predict(input: number[]): number[] {
    console.log('Predicting with input:', input);
    return [0.95]; // confidence score
  }
  
  train(data: TrainingData): void {
    console.log('Training model...');
  }
}

const model = new NeuralNetwork();
console.log(model.predict([1, 2, 3]));
```

### Python (AI/Data Science)
```python
# AI/ML with Python
import numpy as np

# Simple neural network layer
def sigmoid(x):
    return 1 / (1 + np.exp(-x))

# Training data
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
y = np.array([[0], [1], [1], [0]])  # XOR

# Forward pass
weights = np.random.randn(2, 1)
predictions = sigmoid(np.dot(X, weights))

print('Predictions:', predictions)
```

### R (Statistical AI)
```r
# Machine Learning in R
library(stats)

# Create dataset
data <- data.frame(
  x = c(1, 2, 3, 4, 5),
  y = c(2, 4, 5, 4, 5)
)

# Linear regression model
model <- lm(y ~ x, data = data)

# Predictions
predictions <- predict(model, data)
print(predictions)

# Model summary
summary(model)
```

### SQL/PostgreSQL (Database for AI Apps)
```sql
-- Create AI training data table
CREATE TABLE IF NOT EXISTS training_data (
  id SERIAL PRIMARY KEY,
  features JSONB,
  label VARCHAR(50),
  created_at TIMESTAMP DEFAULT NOW()
);

-- Insert training samples
INSERT INTO training_data (features, label) VALUES
  ('{"x": 1, "y": 2}', 'positive'),
  ('{"x": -1, "y": -2}', 'negative');

-- Query for model training
SELECT features, label, COUNT(*) as count
FROM training_data
GROUP BY label, features;
```

### Go (High-Performance AI Servers)
```go
package main

import (
    "fmt"
    "math"
)

// Sigmoid activation function
func sigmoid(x float64) float64 {
    return 1 / (1 + math.Exp(-x))
}

// Simple perceptron
type Perceptron struct {
    weights []float64
    bias    float64
}

func (p *Perceptron) Predict(inputs []float64) float64 {
    sum := p.bias
    for i, input := range inputs {
        sum += input * p.weights[i]
    }
    return sigmoid(sum)
}

func main() {
    p := Perceptron{
        weights: []float64{0.5, 0.5},
        bias:    -0.7,
    }
    
    result := p.Predict([]float64{1.0, 1.0})
    fmt.Printf("Prediction: %.4f\\n", result)
}
```

### Rust (Safe AI Systems)
```rust
// Safe, fast AI computations
fn sigmoid(x: f64) -> f64 {
    1.0 / (1.0 + (-x).exp())
}

struct Neuron {
    weights: Vec<f64>,
    bias: f64,
}

impl Neuron {
    fn activate(&self, inputs: &[f64]) -> f64 {
        let sum: f64 = inputs.iter()
            .zip(&self.weights)
            .map(|(i, w)| i * w)
            .sum::<f64>() + self.bias;
        sigmoid(sum)
    }
}

fn main() {
    let neuron = Neuron {
        weights: vec![0.5, 0.5],
        bias: -0.7,
    };
    
    let output = neuron.activate(&[1.0, 1.0]);
    println!("Output: {:.4}", output);
}
```

### Ruby (AI Web Apps)
```ruby
# AI-powered web service in Ruby
class NeuralNetworkAPI
  def initialize
    @weights = [0.5, 0.5]
    @bias = -0.7
  end
  
  def sigmoid(x)
    1 / (1 + Math.exp(-x))
  end
  
  def predict(inputs)
    sum = @bias + inputs.zip(@weights).map { |i, w| i * w }.sum
    sigmoid(sum)
  end
end

# Create and use model
model = NeuralNetworkAPI.new
result = model.predict([1.0, 1.0])
puts "Prediction: #{result.round(4)}"
```

### PHP (AI API Endpoints)
```php
<?php
// AI model serving with PHP

class SimpleNeuron {
    private $weights;
    private $bias;
    
    public function __construct($weights, $bias) {
        $this->weights = $weights;
        $this->bias = $bias;
    }
    
    private function sigmoid($x) {
        return 1 / (1 + exp(-$x));
    }
    
    public function predict($inputs) {
        $sum = $this->bias;
        for ($i = 0; $i < count($inputs); $i++) {
            $sum += $inputs[$i] * $this->weights[$i];
        }
        return $this->sigmoid($sum);
    }
}

// Use the model
$neuron = new SimpleNeuron([0.5, 0.5], -0.7);
$prediction = $neuron->predict([1.0, 1.0]);
echo "Prediction: " . round($prediction, 4) . "\\n";
?>
```

### Kotlin (Android AI Apps)
```kotlin
// AI on Android with Kotlin
import kotlin.math.*

class Neuron(
    private val weights: DoubleArray,
    private val bias: Double
) {
    private fun sigmoid(x: Double): Double {
        return 1.0 / (1.0 + exp(-x))
    }
    
    fun predict(inputs: DoubleArray): Double {
        val sum = inputs.zip(weights)
            .map { (input, weight) -> input * weight }
            .sum() + bias
        return sigmoid(sum)
    }
}

fun main() {
    val neuron = Neuron(
        weights = doubleArrayOf(0.5, 0.5),
        bias = -0.7
    )
    
    val prediction = neuron.predict(doubleArrayOf(1.0, 1.0))
    println("Prediction: %.4f".format(prediction))
}
```

### Bash (AI DevOps Automation)
```bash
#!/bin/bash
# AI model deployment automation

MODEL_PATH="/models/ai_model.pkl"
API_PORT=8080

echo "🤖 AI Model Deployment Script"
echo "================================"

# Check if model exists
if [ ! -f "$MODEL_PATH" ]; then
    echo "❌ Model not found at $MODEL_PATH"
    exit 1
fi

echo "✅ Model found"

# Start AI server
echo "🚀 Starting AI API server on port $API_PORT..."
python3 -m ai_server --model "$MODEL_PATH" --port $API_PORT &

# Health check
sleep 2
if curl -s http://localhost:$API_PORT/health > /dev/null; then
    echo "✅ AI server is running!"
else
    echo "❌ Server failed to start"
    exit 1
fi

echo "🎉 Deployment complete!"
```

---

## 🔧 Installation Guide

### Install All Optional Languages (Ubuntu/Debian)
```bash
# Update package list
sudo apt-get update

# Install Ruby
sudo apt-get install -y ruby-full

# Install PHP
sudo apt-get install -y php php-cli

# Install R
sudo apt-get install -y r-base

# Install PostgreSQL client
sudo apt-get install -y postgresql-client

# Verify installations
ruby --version
php --version
Rscript --version
psql --version
```

### Install Kotlin
```bash
# Download and install Kotlin
curl -s https://get.sdkman.io | bash
source "$HOME/.sdkman/bin/sdkman-init.sh"
sdk install kotlin
```

### Install Swift (Linux)
```bash
# Download Swift from swift.org
wget https://swift.org/builds/swift-5.9-release/ubuntu2004/swift-5.9-RELEASE/swift-5.9-RELEASE-ubuntu20.04.tar.gz
tar xzf swift-5.9-RELEASE-ubuntu20.04.tar.gz
sudo mv swift-5.9-RELEASE-ubuntu20.04 /usr/local/swift
echo 'export PATH=/usr/local/swift/usr/bin:$PATH' >> ~/.bashrc
source ~/.bashrc
```

---

## 🎯 Best Practices by Use Case

### AI/ML Development
**Best Choice:** Python or R
- **Python**: TensorFlow, PyTorch, Hugging Face
- **R**: Statistical models, data visualization
- **TypeScript**: Type-safe AI web apps

### Web Applications
**Best Choice:** JavaScript/TypeScript, PHP, or Ruby
- **TypeScript**: React, Next.js, Node.js apps
- **PHP**: WordPress, Laravel
- **Ruby**: Rails applications

### High-Performance AI
**Best Choice:** Rust, C++, or Go
- **Rust**: Memory-safe, no GC overhead
- **C++**: Maximum performance
- **Go**: Concurrent processing

### Mobile AI Apps
**Best Choice:** Kotlin or Swift
- **Kotlin**: Android with TensorFlow Lite
- **Swift**: iOS with Core ML

### Database & Analytics
**Best Choice:** SQL/PostgreSQL
- Store training data
- Query large datasets
- Build AI dashboards

### DevOps & Automation
**Best Choice:** Bash or Python
- **Bash**: System scripts, CI/CD
- **Python**: Complex automation

---

## 🧪 Testing Language Support

Run this in each language to test:

**Test Script:**
```
console.log('Hello from KSR Shiesty Vibes IDE!');  // JavaScript
puts "Hello from KSR Shiesty Vibes IDE!"           // Ruby
echo "Hello from KSR Shiesty Vibes IDE!";          // PHP
print("Hello from KSR Shiesty Vibes IDE!")         # Python
```

---

## 📊 Monaco Editor Support

All languages have full syntax highlighting and IntelliSense in Monaco Editor:
- ✅ Auto-completion
- ✅ Syntax checking
- ✅ Code folding
- ✅ Error detection
- ✅ Multiple cursors
- ✅ Find/Replace

---

## 🎓 Learning Resources

### Python (AI/ML)
- [TensorFlow Tutorials](https://tensorflow.org/tutorials)
- [PyTorch Documentation](https://pytorch.org/tutorials)
- [Scikit-learn Guide](https://scikit-learn.org)

### TypeScript
- [TypeScript Handbook](https://typescriptlang.org/docs)
- [React with TypeScript](https://react-typescript-cheatsheet.netlify.app)

### R (Data Science)
- [R for Data Science](https://r4ds.had.co.nz)
- [Machine Learning with R](https://cran.r-project.org/web/views/MachineLearning.html)

### SQL/PostgreSQL
- [PostgreSQL Tutorial](https://postgresql.org/docs/current/tutorial.html)
- [SQL for Data Science](https://mode.com/sql-tutorial)

---

## 💡 Pro Tips

1. **For AI Projects:** Start with Python, add TypeScript for web frontend
2. **For Performance:** Use Rust or C++ for ML inference
3. **For Mobile AI:** Use Kotlin (Android) or Swift (iOS)
4. **For Databases:** Use PostgreSQL for storing training data
5. **For Automation:** Use Bash for deployment scripts

---

**Ready to build with 17 languages!** Choose the right tool for your project. 🚀
