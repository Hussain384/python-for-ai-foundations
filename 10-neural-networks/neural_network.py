"""A small neural network: hidden layers + activation functions.

    input -> weights -> activation -> weights -> output
"""

import torch
from torch import nn

torch.manual_seed(0)

# --- a problem a straight line cannot solve: XOR ------------------------------
# Output is 1 when the two inputs DIFFER, 0 when they are the same.
x = torch.tensor([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
y = torch.tensor([[0.0], [1.0], [1.0], [0.0]])


def train(model, epochs=2000, lr=0.05):
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    loss_function = nn.BCEWithLogitsLoss()
    for _ in range(epochs):
        loss = loss_function(model(x), y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    return loss.item()


def accuracy(model):
    with torch.no_grad():
        return ((torch.sigmoid(model(x)) > 0.5).float() == y).float().mean().item()


# --- 1. linear model: stuck ---------------------------------------------------
linear = nn.Linear(2, 1)
loss = train(linear)
print(f"linear model:  loss={loss:.3f} accuracy={accuracy(linear):.2f}")  # about 0.5 = guessing

# --- 2. add a hidden layer WITH an activation: solved ---------------------------
network = nn.Sequential(
    nn.Linear(2, 8),  # input (2) -> 8 hidden units
    nn.ReLU(),  # activation: the non-linear step
    nn.Linear(8, 1),  # hidden (8) -> output (1)
)
loss = train(network)
print(f"neural network: loss={loss:.3f} accuracy={accuracy(network):.2f}")  # 1.00

# WHY the activation matters: without it, two linear layers collapse into ONE
# linear layer (a straight line again). The activation bends the line, so stacked
# layers can build curves and complex shapes.

# --- what is inside ------------------------------------------------------------
for name, parameter in network.named_parameters():
    print(f"{name:10} shape={tuple(parameter.shape)}")
print("total parameters:", sum(p.numel() for p in network.parameters()))
# Layer 0 weight (8, 2): 8 hidden units, each with one weight per input.
# Layer 2 weight (1, 8): the output combines the 8 hidden values.

# --- the forward pass by hand: the same math as network(x) ---------------------
w1, b1 = network[0].weight, network[0].bias
w2, b2 = network[2].weight, network[2].bias
with torch.no_grad():
    hidden = torch.relu(x @ w1.T + b1)  # (4, 2) @ (2, 8) + (8,) -> (4, 8)
    output = hidden @ w2.T + b2  # (4, 8) @ (8, 1) + (1,) -> (4, 1)
    print("hidden shape:", tuple(hidden.shape), "| output shape:", tuple(output.shape))
    print("same as network(x):", torch.allclose(output, network(x)))

# --- activation functions: shapes -------------------------------------------------
z = torch.tensor([-2.0, -0.5, 0.0, 1.0, 3.0])
print("relu    ", torch.relu(z).tolist())  # max(0, z): the common default for hidden layers
print("sigmoid ", [round(v, 2) for v in torch.sigmoid(z).tolist()])  # 0 to 1: binary output
print("tanh    ", [round(v, 2) for v in torch.tanh(z).tolist()])  # -1 to 1
print("softmax ", [round(v, 2) for v in torch.softmax(z, dim=0).tolist()])  # sums to 1: many classes


# --- writing your own network as a class (the standard way) --------------------
class SmallNet(nn.Module):
    def __init__(self, n_inputs, n_hidden, n_outputs):
        super().__init__()
        self.hidden = nn.Linear(n_inputs, n_hidden)
        self.activation = nn.ReLU()
        self.output = nn.Linear(n_hidden, n_outputs)

    def forward(self, x):  # defines how data flows: input -> hidden -> activation -> output
        x = self.hidden(x)
        x = self.activation(x)
        return self.output(x)


net = SmallNet(2, 8, 1)
print(net)
print("output shape for a batch of 5:", tuple(net(torch.rand(5, 2)).shape))  # (5, 1)
# You call net(x), never net.forward(x). PyTorch runs forward() for you.

# "Deep" learning = many layers like this. A Transformer is built from the same pieces:
# linear layers, activations, and a clever way (attention) of mixing the inputs.
