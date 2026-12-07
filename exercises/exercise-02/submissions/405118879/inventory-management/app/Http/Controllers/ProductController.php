<?php

namespace App\Http\Controllers;

use App\Models\Product;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
class ProductController extends Controller
{
    // 1. View product stock
    public function show(string $id)
    {
        $product = Product::findOrFail($id);

        return response()->json([
            'product_id' => $product->id,
            'name' => $product->name,
            'quantity' => $product->quantity,
        ]);
    }

    // 2. Decrease product stock
    public function decrease(Request $request, string $id)
    {
        $validated = $request->validate([
            'quantity' => ['required', 'integer', 'min:1'],
        ]);

        $result = DB::transaction(function () use ($id, $validated) {

            $product = Product::whereKey($id)
                ->lockForUpdate()
                ->firstOrFail();

            $previousQuantity = $product->quantity;
            $requestedQuantity = $validated['quantity'];

            if ($requestedQuantity > $previousQuantity) {
                return [
                    'error' => true,
                    'available_quantity' => $previousQuantity,
                ];
            }

            $product->quantity =
                $previousQuantity - $requestedQuantity;

            $product->save();

            return [
                'error' => false,
                'product_id' => $product->id,
                'previous_quantity' => $previousQuantity,
                'new_quantity' => $product->quantity,
            ];
        });

        if ($result['error']) {
            return response()->json([
                'message' => 'Insufficient stock',
                'available_quantity' => $result['available_quantity'],
            ], 422);
        }

        return response()->json([
            'message' => 'Stock decreased successfully',
            ...$result,
        ]);
    }

    // 3. Increase product stock
    public function increase(Request $request, string $id)
    {
        $validated = $request->validate([
            'quantity' => ['required', 'integer', 'min:1'],
        ]);

        $result = DB::transaction(function () use ($id, $validated) {

            $product = Product::whereKey($id)
                ->lockForUpdate()
                ->firstOrFail();

            $previousQuantity = $product->quantity;

            $product->quantity =
                $previousQuantity + $validated['quantity'];

            $product->save();

            return [
                'product_id' => $product->id,
                'previous_quantity' => $previousQuantity,
                'new_quantity' => $product->quantity,
            ];
        });

        return response()->json([
            'message' => 'Stock increased successfully',
            ...$result,
        ]);
    }
}
