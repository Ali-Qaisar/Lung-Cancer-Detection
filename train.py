import os, sys, json, argparse
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras import mixed_precision

# -----------------------------
# CONFIGURATION & DEFAULTS
# -----------------------------
DEFAULT_DATA_DIR = "Sample/The IQ-OTHNCCD lung cancer dataset/The IQ-OTHNCCD lung cancer dataset"

parser = argparse.ArgumentParser()
parser.add_argument('--data_dir', type=str, default=DEFAULT_DATA_DIR, help="Path to dataset")
parser.add_argument('--batch_size', type=int, default=16, help="Lowered to 16 for B4 stability")
parser.add_argument('--epochs', type=int, default=40)
parser.add_argument('--img_size', type=int, default=380, help="EfficientNetB4 Standard")
parser.add_argument('--mode', type=str, default='train', choices=['train', 'infer', 'export'])
parser.add_argument('--model', type=str, default='lung_cancer_model.keras')
parser.add_argument('--image', type=str)
args = parser.parse_args()

BATCH = args.batch_size
EPOCHS = args.epochs
IMG_SIZE = args.img_size
DATA_DIR = args.data_dir

# -----------------------------
# SYSTEM & GPU SETUP
# -----------------------------
print(f"🚀 System Initializing...")
print(f"   TensorFlow: {tf.__version__}")
print(f"   Mode: {args.mode.upper()}")

gpus = tf.config.list_physical_devices('GPU')
if gpus:
    try:
        for g in gpus:
            tf.config.experimental.set_memory_growth(g, True)
        print(f"   ✅ GPU Detected: {len(gpus)} device(s)")
        # mixed_precision.set_global_policy('mixed_float16') # DISABLED for stability
        # print(f"   ✅ Mixed Precision: ENABLED")
    except Exception as e:
        print(f"   ⚠️ GPU Warning: {e}")
else:
    print("   ⚠️ No GPU detected. Running on CPU (Expect slower training)")

# -----------------------------
# CUSTOM CALLBACKS
# -----------------------------
class AUCProfessionalCallback(keras.callbacks.Callback):
    def __init__(self, patience=10):
        super().__init__()
        self.best_auc = -1.0
        self.best_epoch = 0
        self.wait = 0
        self.patience = patience

    def on_epoch_end(self, epoch, logs=None):
        logs = logs or {}
        train_auc = logs.get('auc')
        val_auc = logs.get('val_auc')
        acc = logs.get('accuracy')
        val_acc = logs.get('val_accuracy')

        # Custom minimized display
        if val_auc is not None:
            if val_auc > self.best_auc:
                self.best_auc = float(val_auc)
                self.best_epoch = epoch + 1
                self.wait = 0
                print(f"\n   ✅ EPOCH {epoch+1}: Val AUC: {val_auc:.4f} (Acc: {val_acc:.2%})")
                self.model.save(args.model)
            else:
                self.wait += 1
                if epoch % 1 == 0: # Print every epoch
                     print(f"   Epoch {epoch+1}: Val AUC: {val_auc:.4f} | Wait: {self.wait}/{self.patience}")

        if self.wait >= self.patience:
            print(f"\n⛔ Early Stopping. Best AUC: {self.best_auc:.4f} at Epoch {self.best_epoch}")
            self.model.stop_training = True

# -----------------------------
# MODEL BUILDER
# -----------------------------
def build_model(num_classes):
    print(f"\n🏗️  Building EfficientNetV2B3 (Input: {IMG_SIZE}x{IMG_SIZE})...")
    
    inputs = keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3))

    # Base Model with explicit input tensor
    base = tf.keras.applications.EfficientNetV2B3(
        weights='imagenet', 
        include_top=False, 
        input_tensor=inputs
    )
    # We will unfreeze specific top layers for better adaptation
    base.trainable = True
    for layer in base.layers[:-50]: # Freeze all but last 50 layers
        layer.trainable = False
    
    # Augmentation inside model (GPU accelerated)
    x = layers.RandomFlip("horizontal_and_vertical")(base.output)
    x = layers.RandomRotation(0.2)(x)
    x = layers.RandomContrast(0.2)(x)

    x = layers.GlobalAveragePooling2D()(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dense(1024, activation='relu')(x)
    x = layers.Dropout(0.5)(x)
    x = layers.Dense(512, activation='relu')(x)
    x = layers.Dropout(0.4)(x)
    
    # Output
    outputs = layers.Dense(num_classes, activation='softmax', dtype='float32')(x)
    model = keras.Model(inputs, outputs)

    # Optimizer with Weight Decay (AdamW)
    optimizer = keras.optimizers.AdamW(learning_rate=1e-4, weight_decay=1e-4)
    
    model.compile(
        optimizer=optimizer, 
        loss='categorical_crossentropy', 
        metrics=['accuracy', keras.metrics.AUC(name='auc')]
    )
    return model

# -----------------------------
# MAIN EXECUTION
# -----------------------------
if __name__ == "__main__":
    
    if args.mode == 'train':
        if not os.path.exists(DATA_DIR):
            print(f"\n❌ Error: Dataset path not found: {DATA_DIR}")
            print("   Please specify correct path with --data_dir")
            sys.exit(1)

        # Clean old model to avoid shape errors
        if os.path.exists(args.model):
            try:
                os.remove(args.model)
                print("   🗑️  Cleaned up old model file")
            except: pass
            
        keras.backend.clear_session()

        print("\n📥 Loading Dataset (Generator Mode)...")
        # Use simple Train/Val split (Memory Safe)
        train_ds = keras.utils.image_dataset_from_directory(
            DATA_DIR,
            validation_split=0.2,
            subset="training",
            seed=1337,
            image_size=(IMG_SIZE, IMG_SIZE),
            batch_size=BATCH,
            label_mode='categorical',
            color_mode='rgb'
        )
        
        val_ds = keras.utils.image_dataset_from_directory(
            DATA_DIR,
            validation_split=0.2,
            subset="validation",
            seed=1337,
            image_size=(IMG_SIZE, IMG_SIZE),
            batch_size=BATCH,
            label_mode='categorical',
            color_mode='rgb'
        )

        class_names = train_ds.class_names
        print(f"   Classes Detected: {class_names}")
        
        # Save labels for inference later
        with open('class_labels.json', 'w') as f:
            json.dump({i: n for i, n in enumerate(class_names)}, f)

        # Optimize Dataset Pipeline
        AUTOTUNE = tf.data.AUTOTUNE
        train_ds = train_ds.cache().prefetch(buffer_size=AUTOTUNE)
        val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)

        # Build & Train
        model = build_model(len(class_names))
        
        print(f"\n🔥 Starting Training for {EPOCHS} Epochs...")
        model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=EPOCHS,
            callbacks=[
                AUCProfessionalCallback(patience=10),
                # TensorBoard log is optional, removed as per user request ("No logs folder")
            ],
            verbose=1
        )
        
        print(f"\n✅ Training Complete. Best model saved as '{args.model}'")

    elif args.mode == 'infer':
        if not args.image or not os.path.exists(args.image):
            print("❌ Error: Please provide a valid image path safely with --image")
            sys.exit(1)
            
        print(f"\n🔎 Analyzing: {args.image}")
        model = keras.models.load_model(args.model)
        
        # TTA (Test Time Augmentation)
        img = keras.utils.load_img(args.image, target_size=(IMG_SIZE, IMG_SIZE))
        img_arr = keras.utils.img_to_array(img)
        img_tensor = tf.expand_dims(img_arr, 0)
        
        # Simple TTA: Predict original + flipped
        preds = []
        preds.append(model.predict(img_tensor, verbose=0))
        preds.append(model.predict(tf.image.flip_left_right(img_tensor), verbose=0))
        
        avg_pred = np.mean(preds, axis=0)
        class_idx = np.argmax(avg_pred)
        confidence = float(np.max(avg_pred))
        
        try:
            with open('class_labels.json') as f:
                labels = json.load(f)
            label_name = labels[str(class_idx)]
        except:
            label_name = f"Class {class_idx}"

        print(f"\n✅ RESULT: {label_name.upper()}")
        print(f"   Confidence: {confidence:.2%}")
        
    elif args.mode == 'export':
        print("\n📦 Exporting to ONNX...")
        try:
            os.system(f"python -m tf2onnx.convert --saved-model {args.model} --output model.onnx")
            print("   ✅ Exported: model.onnx")
        except Exception as e:
            print(f"   ❌ Export failed: {e}")
