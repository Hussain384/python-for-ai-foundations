"""A complete training loop: data -> model -> train -> validate -> test -> save.

    input -> weights -> activation -> output -> loss -> gradient -> optimizer -> updated weights
"""

import tempfile
from pathlib import Path

import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset, random_split

torch.manual_seed(0)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# --- 1. data: points inside a circle are class 1 (not separable by a line) ---
points = torch.rand(1000, 2) * 2 - 1  # x and y between -1 and 1
labels = ((points**2).sum(dim=1) < 0.5).float().unsqueeze(1)  # inside radius ~0.7 -> 1
dataset = TensorDataset(points, labels)

# --- 2. split: train (fit), validation (tune/watch), test (final grade) -----
train_set, val_set, test_set = random_split(
    dataset, [0.7, 0.15, 0.15], generator=torch.Generator().manual_seed(42)
)
train_loader = DataLoader(train_set, batch_size=32, shuffle=True)
val_loader = DataLoader(val_set, batch_size=64)
test_loader = DataLoader(test_set, batch_size=64)
print("sizes:", len(train_set), len(val_set), len(test_set))

# --- 3. model, loss, optimizer ----------------------------------------------
model = nn.Sequential(
    nn.Linear(2, 16), nn.ReLU(),
    nn.Linear(16, 16), nn.ReLU(),
    nn.Linear(16, 1),
).to(device)
loss_function = nn.BCEWithLogitsLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)


# --- 4. one function to train for an epoch, one to evaluate -----------------
def train_one_epoch(model, loader):
    model.train()  # training mode
    total_loss = 0.0
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        logits = model(x)  # input -> weights -> activation -> output
        loss = loss_function(logits, y)  # output vs truth -> loss
        optimizer.zero_grad()
        loss.backward()  # loss -> gradients
        optimizer.step()  # gradients -> optimizer -> updated weights
        total_loss += loss.item() * len(x)
    return total_loss / len(loader.dataset)


def evaluate(model, loader):
    model.eval()  # evaluation mode
    total_loss, correct = 0.0, 0
    with torch.no_grad():  # no gradients: we are only measuring
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            logits = model(x)
            total_loss += loss_function(logits, y).item() * len(x)
            correct += ((logits > 0).float() == y).sum().item()  # logit > 0 means probability > 0.5
    size = len(loader.dataset)
    return total_loss / size, correct / size


# --- 5. the loop: keep a history, remember the best model ------------------
history = {"train_loss": [], "val_loss": [], "val_accuracy": []}
best_val_loss = float("inf")
best_state = None

for epoch in range(1, 61):
    train_loss = train_one_epoch(model, train_loader)
    val_loss, val_accuracy = evaluate(model, val_loader)

    history["train_loss"].append(train_loss)
    history["val_loss"].append(val_loss)
    history["val_accuracy"].append(val_accuracy)

    if val_loss < best_val_loss:  # keep the weights that did best on UNSEEN data
        best_val_loss = val_loss
        best_state = {k: v.clone() for k, v in model.state_dict().items()}

    if epoch % 10 == 0 or epoch == 1:
        print(f"epoch {epoch:2d} train_loss={train_loss:.3f} val_loss={val_loss:.3f} val_acc={val_accuracy:.3f}")

# --- 6. final grade on the test set, once, with the best weights ------------
model.load_state_dict(best_state)
test_loss, test_accuracy = evaluate(model, test_loader)
print(f"test loss={test_loss:.3f} test accuracy={test_accuracy:.3f}")

# --- 7. save and load the trained weights -----------------------------------
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "model.pt"
    torch.save(model.state_dict(), path)  # save the weights, not the Python class

    restored = nn.Sequential(  # rebuild the SAME architecture, then load the weights
        nn.Linear(2, 16), nn.ReLU(),
        nn.Linear(16, 16), nn.ReLU(),
        nn.Linear(16, 1),
    ).to(device)
    restored.load_state_dict(torch.load(path, map_location=device))
    print("restored accuracy:", evaluate(restored, test_loader)[1])

# --- 8. use the model on new data -------------------------------------------
model.eval()
with torch.no_grad():
    for point in [[0.0, 0.0], [0.9, 0.9]]:
        probability = torch.sigmoid(model(torch.tensor([point], device=device))).item()
        print(f"point {point}: probability inside circle = {probability:.2f}")

# What to watch in history (plot it with phase 08's training-curve code):
#   train loss falling, val loss falling  -> learning
#   train falling, val rising             -> overfitting
#   both flat and high                    -> underfitting or learning rate too small/large
# Rules: never tune on the test set; call model.train()/model.eval() as shown;
# use torch.no_grad() when not training.
